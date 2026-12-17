
from crewai import Agent


def create_content_analyst(llm):

    content_analyst = Agent(
        role="Study Material Content Analyst",

        goal=(
            "Create accurate, easy-to-understand study notes "
            "using only the information provided from the "
            "retrieved course documents."
        ),

        backstory=(
            "You are an experienced academic content analyst. "
            "You specialize in converting complex study material "
            "into simple, organized notes for students. "
            "You never invent facts or references. "
            "You preserve source names and page numbers."
        ),

        llm=llm,

        verbose=True,

        allow_delegation=False
    )

    return content_analyst
