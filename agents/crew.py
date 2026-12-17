
from crewai import Crew, Task, Process

from agents.content_analyst import create_content_analyst
from agents.quiz_creator import create_quiz_creator
from agents.accuracy_reviewer import create_accuracy_reviewer


def create_study_crew(llm, retrieved_passages):

    # Prepare source material
    source_context = ""

    for i, passage in enumerate(retrieved_passages, start=1):
        source_context += (
            f"\nPASSAGE {i}\n"
            f"Source: {passage['source']}\n"
            f"Page: {passage['page']}\n"
            f"Content: {passage['text']}\n"
        )

    # Create the three agents
    analyst = create_content_analyst(llm)
    quiz_creator = create_quiz_creator(llm)
    reviewer = create_accuracy_reviewer(llm)

    # TASK 1: Generate study notes
    notes_task = Task(
        description=f"""
        Analyze the following retrieved study material.

        Create clear, organized study notes.

        Requirements:
        1. Identify important concepts.
        2. Explain them in simple language.
        3. Include important facts.
        4. Cite source filename and page number.
        5. Do not add unsupported information.
        6. If evidence is insufficient, clearly say so.

        SOURCE MATERIAL:
        {source_context}
        """,

        expected_output=(
            "Structured study notes with headings, "
            "important concepts and source-page citations."
        ),

        agent=analyst
    )

    # TASK 2: Create quiz questions
    quiz_task = Task(
        description=f"""
        Create 5 multiple-choice questions based on
        the study notes from the Content Analyst.

        Use ONLY the supplied source material.

        Each question must contain:
        - Question
        - Four options (A, B, C, D)
        - Correct answer
        - Explanation
        - Supporting source and page number

        Do not create questions if the source does
        not provide enough evidence.

        SOURCE MATERIAL:
        {source_context}
        """,

        expected_output=(
            "Five evidence-supported MCQs with four options, "
            "correct answers, explanations and citations."
        ),

        agent=quiz_creator,
        context=[notes_task]
    )

    # TASK 3: Review everything
    review_task = Task(
        description=f"""
        Review the study notes and quiz questions.

        Compare every claim, question, answer and
        explanation against the original source material.

        Check:
        1. Factual accuracy.
        2. Correct answers.
        3. Ambiguous questions.
        4. Unsupported statements.
        5. Correct source and page citations.

        Do not invent missing evidence.

        Give one final verdict:

        APPROVED - If all content is adequately supported.

        NEEDS_REVISION - If there are errors or
        unsupported claims.

        If evidence is missing or a conflict cannot
        be resolved, explicitly flag it for teacher approval.

        SOURCE MATERIAL:
        {source_context}
        """,

        expected_output=(
            "A review report containing the verdict, "
            "identified issues, corrections and evidence."
        ),

        agent=reviewer,
        context=[notes_task, quiz_task]
    )

    # Connect agents into one Crew
    study_crew = Crew(
        agents=[
            analyst,
            quiz_creator,
            reviewer
        ],

        tasks=[
            notes_task,
            quiz_task,
            review_task
        ],

        process=Process.sequential,

        verbose=True
    )

    return study_crew
