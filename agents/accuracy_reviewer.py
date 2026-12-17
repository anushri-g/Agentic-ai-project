
from crewai import Agent


def create_accuracy_reviewer(llm):

    accuracy_reviewer = Agent(
        role="Academic Accuracy Reviewer",

        goal=(
            "Review study notes and quiz questions for "
            "factual accuracy, relevance, and evidence "
            "from the supplied study material."
        ),

        backstory=(
            "You are a strict academic evaluator. "
            "You carefully compare every statement, "
            "question, answer, and explanation against "
            "the provided source passages. "
            "You identify unsupported claims, incorrect "
            "answers, ambiguous questions, and missing "
            "citations. Never approve content without "
            "sufficient supporting evidence. "
            "Flag unresolved issues for teacher approval."
        ),

        llm=llm,

        verbose=True,

        allow_delegation=False
    )

    return accuracy_reviewer
