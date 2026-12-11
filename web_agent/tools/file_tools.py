from pathlib import Path
import re



# Projektin juurihakemisto:
# ai-web-agent/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Kaikki agentin luomat verkkosivustot tallennetaan tänne.
GENERATED_PROJECTS_DIR = PROJECT_ROOT / "generated_projects"

# Agentti saa tallentaa vain nämä tiedostot.
ALLOWED_FILES = {
    "index.html",
    "style.css",
    "script.js",
}


def _validate_project_name(project_name: str) -> str:
    """
    Tarkistaa projektin nimen ja estää vaaralliset polut.
    """
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,49}", project_name):
        raise ValueError(
            "Virheellinen projektin nimi. "
            "Käytä vain kirjaimia, numeroita, väliviivoja ja alaviivoja."
        )

    return project_name


def create_project_directory(project_name: str) -> dict:
    """
    Luo uuden verkkosivuprojektin kansion generated_projects-hakemistoon.

    Args:
        project_name: Projektin turvallinen nimi, esimerkiksi kahvila_sivusto.

    Returns:
        Sanakirja, jossa kerrotaan luomisen onnistumisesta tai virheestä.
    """
    try:
        project_name = _validate_project_name(project_name)

        GENERATED_PROJECTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        project_path = (
            GENERATED_PROJECTS_DIR / project_name
        ).resolve()

        # Varmistaa, ettei polku poistu generated_projects-kansiosta.
        project_path.relative_to(GENERATED_PROJECTS_DIR.resolve())

        project_path.mkdir(
            parents=True,
            exist_ok=True
        )

        return {
            "status": "success",
            "message": f"Projektikansio luotu: {project_name}",
            "project_name": project_name,
        }

    except (ValueError, OSError) as error:
        return {
            "status": "error",
            "message": str(error),
        }


def save_project_file(
    project_name: str,
    file_name: str,
    content: str
) -> dict:
    """
    Tallentaa verkkosivuprojektin HTML-, CSS- tai JavaScript-tiedoston.

    Args:
        project_name: Projektin nimi generated_projects-kansiossa.
        file_name: Sallittu tiedostonimi: index.html, style.css tai script.js.
        content: Tallennettavan tiedoston koko sisältö tekstimuodossa.

    Returns:
        Sanakirja, jossa kerrotaan tallennuksen onnistumisesta tai virheestä.
    """
    try:
        project_name = _validate_project_name(project_name)

        if file_name not in ALLOWED_FILES:
            raise ValueError(
                "Sallittuja tiedostoja ovat "
                "index.html, style.css ja script.js."
            )

        if not isinstance(content, str):
            raise ValueError("Tiedoston sisällön pitää olla tekstiä.")

        if len(content) > 500_000:
            raise ValueError("Tiedoston sisältö on liian suuri.")

        project_path = (
            GENERATED_PROJECTS_DIR / project_name
        ).resolve()

        project_path.relative_to(GENERATED_PROJECTS_DIR.resolve())

        if not project_path.is_dir():
            raise ValueError(
                "Projektikansiota ei ole olemassa. "
                "Luo se ensin create_project_directory-työkalulla."
            )

        file_path = (project_path / file_name).resolve()

        # Tarkistetaan myös tiedoston lopullinen polku.
        file_path.relative_to(project_path)

        file_path.write_text(
            content,
            encoding="utf-8"
        )

        return {
            "status": "success",
            "message": f"Tiedosto {file_name} tallennettu.",
            "project_name": project_name,
            "file_name": file_name,
        }

    except (ValueError, OSError) as error:
        return {
            "status": "error",
            "message": str(error),
        }