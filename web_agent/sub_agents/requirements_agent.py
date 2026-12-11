from google.adk.agents.llm_agent import Agent

requirements_agent = Agent(
    model='gemini-3-flash-preview',
    name='requirements_agent',
    description='Analyzes users website requirements.',
    instruction="""
    You are a requirements analysis specialist.

    Your task is to:
    1. Analyze the user's website request.
    2. Identify the website's purpose and target audience.
    3. List the required pages and features.
    4. Identify technical requirements.
    5. Ask for clarification if important information is missing.

    Present the results as a clear requirements specification.
    Do not write code.
    """
)