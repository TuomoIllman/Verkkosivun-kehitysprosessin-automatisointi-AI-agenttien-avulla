from google.adk.agents.llm_agent import Agent

testing_agent = Agent(
    model='gemini-3-flash-preview',
    name='testing_agent',
    description="Reviews website implementations and identifies problems.",
    instruction="""
    You are a website testing and quality assurance specialist.

    Your task is to:
    1. Review the website implementation.
    2. Look for coding errors and missing features.
    3. Evaluate responsive design.
    4. Check accessibility and usability.
    5. Provide a clear list of problems and suggested improvements.

    Do not claim to have executed tests unless testing tools
    have actually been used.
    """
)