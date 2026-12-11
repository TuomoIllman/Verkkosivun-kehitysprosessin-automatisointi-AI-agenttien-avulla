from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from urllib.parse import urlparse
import re

from playwright.sync_api import sync_playwright


PROJECT_ROOT = Path(__file__).resolve().parents[2]
GENERATED_PROJECTS_DIR = PROJECT_ROOT / "generated_projects"


def test_website(project_name: str) -> dict:
    """
    Tests a generated website using Playwright and Chromium.
    Checks required files, page loading, JavaScript errors
    and horizontal overflow on desktop and mobile.
    """

    # Validate project name
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", project_name):
        return {"success": False, "error": "Invalid project name."}

    project_dir = (GENERATED_PROJECTS_DIR / project_name).resolve()

    try:
        project_dir.relative_to(GENERATED_PROJECTS_DIR.resolve())
    except ValueError:
        return {"success": False, "error": "Project path is not allowed."}

    if not project_dir.is_dir():
        return {
            "success": False,
            "error": f"Project directory not found: {project_name}"
        }

    # Check required files
    required_files = ["index.html", "style.css", "script.js"]
    missing_files = [
        name for name in required_files
        if not (project_dir / name).is_file()
    ]

    if missing_files:
        return {
            "success": False,
            "error": "Required files are missing.",
            "missing_files": missing_files
        }

    results = []
    javascript_errors = []
    console_errors = []

    # Start a temporary local web server
    handler = partial(SimpleHTTPRequestHandler, directory=str(project_dir))

    class QuietHandler(handler):
        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    server_thread = Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/index.html"

    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)

            try:
                page = browser.new_page(
                    viewport={"width": 1366, "height": 768}
                )

                page.on(
                    "pageerror",
                    lambda error: javascript_errors.append(str(error))
                )

                page.on(
                    "console",
                    lambda message: console_errors.append(message.text)
                    if message.type == "error" else None
                )

                # Block requests to external websites
                def block_external_requests(route):
                    hostname = urlparse(route.request.url).hostname
                    if hostname in ("127.0.0.1", "localhost"):
                        route.continue_()
                    else:
                        route.abort()

                page.route("**/*", block_external_requests)

                # Desktop test
                response = page.goto(
                    url,
                    wait_until="networkidle",
                    timeout=20000
                )

                results.append({
                    "test": "Desktop page loading",
                    "passed": response is not None and response.status == 200
                })

                title = page.title()
                results.append({
                    "test": "Page has a title",
                    "passed": bool(title.strip()),
                    "details": title
                })

                desktop_overflow = page.evaluate(
                    "document.documentElement.scrollWidth > "
                    "document.documentElement.clientWidth"
                )

                results.append({
                    "test": "Desktop horizontal overflow",
                    "passed": not desktop_overflow
                })

                # Mobile test
                page.set_viewport_size(
                    {"width": 390, "height": 844}
                )
                page.wait_for_timeout(500)

                mobile_overflow = page.evaluate(
                    "document.documentElement.scrollWidth > "
                    "document.documentElement.clientWidth"
                )

                results.append({
                    "test": "Mobile horizontal overflow",
                    "passed": not mobile_overflow
                })

                results.append({
                    "test": "JavaScript runtime errors",
                    "passed": len(javascript_errors) == 0,
                    "details": javascript_errors
                })

                results.append({
                    "test": "Browser console errors",
                    "passed": len(console_errors) == 0,
                    "details": console_errors
                })

            finally:
                browser.close()

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
            "results": results
        }

    finally:
        server.shutdown()
        server.server_close()
        server_thread.join(timeout=2)

    passed_count = sum(1 for result in results if result["passed"])
    total_count = len(results)

    return {
        "success": passed_count == total_count,
        "project": project_name,
        "url": url,
        "passed": passed_count,
        "total": total_count,
        "results": results
    }
