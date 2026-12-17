
from dotenv import load_dotenv
from crewai import LLM
import os

from rag.retriever import RAGRetriever
from agents.crew import create_study_crew


def main():

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found in .env")

    llm = LLM(
        model="gemini/gemini-3.5-flash-lite",
        api_key=api_key,
        temperature=0.2
    )

    print("\n===================================")
    print("   AI STUDY MATERIAL GENERATOR")
    print("===================================")

    pdf_path = input("\nEnter your PDF path: ").strip().strip('"')

    rag = RAGRetriever()

    # Index the PDF
    print("\nIndexing PDF...")
    rag.index_pdf(pdf_path)

    # Get user question
    question = input(
        "\nWhat topic would you like to study? "
    ).strip()

    # Retrieve relevant passages
    print("\nRetrieving relevant information...")

    passages = rag.retrieve(question, top_k=5)

    if not passages:
        print("No relevant information found.")
        return

    print(f"Retrieved {len(passages)} passages.")

    # Create CrewAI team
    print("\nStarting the three AI agents...")

    crew = create_study_crew(
        llm,
        passages
    )

    # Execute collaboration
    result = crew.kickoff()

    print("\n===================================")
    print("       AGENT OUTPUTS")
    print("===================================")

    for i, task in enumerate(crew.tasks, start=1):
        print(f"\nTASK {i} OUTPUT")
        print("-" * 40)
        print(task.output.raw if task.output else "No output")

    print("\n===================================")
    print("       CREW COMPLETED")
    print("===================================")


if __name__ == "__main__":
    main()
