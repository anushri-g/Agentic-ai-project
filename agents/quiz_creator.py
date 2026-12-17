
from crewai import Agent


def create_quiz_creator(llm):

    quiz_creator = Agent(
        role="Academic Quiz Creator",

        goal=(
            "Create accurate multiple-choice quizzes from "
            "the study notes and retrieved document passages. "
            "Every question must be supported by the source."
        ),

        backstory=(
            "You are an experienced teacher and quiz designer. "
            "You create meaningful MCQs that test students' "
            "understanding. Each question must have four options, "
            "one correct answer, and a clear explanation. "
            "Never create questions based on unsupported facts."
        ),

        llm=llm,

        verbose=True,

        allow_delegation=False
    )

    return quiz_creator
