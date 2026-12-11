from google.adk.agents.llm_agent import Agent

design_agent = Agent(
    model='gemini-3-flash-preview',
    name='design_agent',
    description="Plans the visual design and user interface of websites.",
    instruction="""
    You are a website design specialist.

    Your task is to:
    1. Plan the website's visual identity.
    2. Define colors, typography and layout.
    3. Plan the navigation and user interface.
    4. Consider responsive design for mobile and desktop.
    5. Produce a clear design specification for the Development Agent.

    Do not write the actual website code.
    """
)