
from pathlib import Path
from workflow.graph import build_graph


def main():

    print("=" * 50)
    print("    AI STUDY MATERIAL AND QUIZ GENERATOR")
    print("          LANGGRAPH WORKFLOW TEST")
    print("=" * 50)

    pdf_path = input(
        "\nEnter PDF path: "
    ).strip().strip('"')

    if not Path(pdf_path).is_file():
        print("PDF file not found. Check the path.")
        return

    topic = input(
        "\nEnter your study topic: "
    ).strip()

    if not topic:
        print("Please enter a topic.")
        return

    graph = build_graph()

    initial_state = {
        "pdf_path": pdf_path,
        "topic": topic,
        "max_revisions": 2,
        "revision_count": 0,
        "human_approved": False,
        "conflict_detected": False,
        "workflow_status": "STARTED"
    }

    print("\nStarting LangGraph workflow...")

    result = graph.invoke(
        initial_state,
        config={"recursion_limit": 30}
    )

    print("\n" + "=" * 50)
    print("          FINAL WORKFLOW RESULT")
    print("=" * 50)

    print("Status:", result.get("workflow_status"))
    print("Evidence found:", result.get("evidence_found"))
    print("Conflict detected:", result.get("conflict_detected"))
    print("Revision attempts:", result.get("revision_count"))
    print("Reviewer verdict:", result.get("review_status"))
    print("Human approved:", result.get("human_approved"))

    if result.get("workflow_status") == "APPROVED":

        output_folder = Path("outputs")
        output_folder.mkdir(exist_ok=True)

        output_file = output_folder / "study_material.txt"

        output_file.write_text(
            result["final_output"],
            encoding="utf-8"
        )

        print("\nFinal study material saved to:")
        print(output_file)

    else:
        print("\nOutput was not released.")

    print("\nWORKFLOW COMPLETED")


if __name__ == "__main__":
    main()

