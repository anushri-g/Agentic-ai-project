
import os
import re

from dotenv import load_dotenv
from crewai import LLM
from langgraph.graph import StateGraph, START, END

from workflow.state import StudyState
from rag.retriever import RAGRetriever
from agents.crew import create_study_crew
from a2a_server.client import request_citation_verification

load_dotenv()


# NODE 1: RAG evidence retrieval
def retrieve_evidence(state: StudyState):

    print("\n[NODE 1] Retrieving evidence...")

    rag = RAGRetriever()
    rag.index_pdf(state["pdf_path"])

    passages = rag.retrieve(state["topic"], top_k=5)

    passages = [
        p for p in passages
        if p["distance"] <= 0.65
    ]

    return {
        "retrieved_passages": passages,
        "evidence_found": bool(passages),
        "revision_count": 0,
        "conflict_detected": False,
        "workflow_status": "RUNNING",
        "specialist_status": "NOT VERIFIED",
        "revision_feedback": ""
    }


# NODE 2: CrewAI agents
def run_agents(state: StudyState):

    print("\n[NODE 2] Running CrewAI agents...")

    llm = LLM(
        model="gemini/gemini-3.5-flash-lite",
        api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.2
    )

    crew = create_study_crew(
        llm,
        state["retrieved_passages"]
    )

    feedback = state.get("revision_feedback", "")

    if feedback:
        for task in crew.tasks[:2]:
            task.description += (
                "\n\nPREVIOUS REVIEW FEEDBACK:\n"
                + feedback
                + "\nCorrect these issues using only "
                  "the supplied source evidence."
            )

    crew.tasks[2].description += (
        "\nBegin your response with exactly one line:"
        "\nVERDICT: APPROVED"
        "\nor"
        "\nVERDICT: NEEDS_REVISION"
    )

    crew.kickoff()

    return {
        "study_notes": crew.tasks[0].output.raw,
        "quiz": crew.tasks[1].output.raw,
        "review_report": crew.tasks[2].output.raw,
        "specialist_status": "NOT VERIFIED",
        "specialist_feedback": ""
    }


# NODE 3: Accuracy review
def evaluate_review(state: StudyState):

    print("\n[NODE 3] Evaluating review...")

    report = state["review_report"]
    clean = report.replace("*", "").replace("`", "")

    approved = bool(
        re.search(
            r"(?im)^\s*VERDICT:\s*APPROVED\s*$",
            clean
        )
    )

    rejected = bool(
        re.search(
            r"(?im)^\s*VERDICT:\s*NEEDS[_ ]REVISION\s*$",
            clean
        )
    )

    if approved and not rejected:

        print("Review passed!")

        return {
            "review_status": "APPROVED"
        }

    print("Conflict or uncertain verdict detected!")

    return {
        "review_status": "NEEDS_REVISION",
        "conflict_detected": True,
        "revision_feedback": report
    }


# NODE 4: Independent A2A specialist
def verify_with_specialist(state: StudyState):

    print("\n[A2A NODE] Contacting citation specialist...")

    content = (
        state.get("study_notes", "")
        + "\n\n"
        + state.get("quiz", "")
    )

    try:

        result = request_citation_verification(
            content,
            state["retrieved_passages"]
        )

        feedback = "\n".join(
            part.get("text", "")
            for part in result["message"]["parts"]
        )

        print("\nSPECIALIST FEEDBACK:")
        print(feedback)

        clean = feedback.replace("*", "").replace("`", "")

        passed = bool(
            re.search(
                r"(?im)^\s*VERDICT:\s*PASS\s*$",
                clean
            )
        )

        failed = bool(
            re.search(
                r"(?im)^\s*VERDICT:\s*FAIL\s*$",
                clean
            )
        )

        no_human_required = bool(
            re.search(
                r"(?im)HUMAN REVIEW REQUIRED:\s*NO\b",
                clean
            )
        )

        requires_human = bool(
            re.search(
                r"(?im)HUMAN REVIEW REQUIRED:\s*YES\b",
                clean
            )
        )

        if passed and not failed and no_human_required and not requires_human:

            print("A2A verification passed!")

            return {
                "specialist_status": "PASS",
                "specialist_feedback": feedback
            }

        return {
            "specialist_status": "FAIL",
            "specialist_feedback": feedback,
            "conflict_detected": True,
            "revision_feedback": feedback
        }

    except Exception as error:

        print("A2A communication error:", error)

        return {
            "specialist_status": "ERROR",
            "specialist_feedback": str(error),
            "conflict_detected": True
        }


# NODE 5: Automatic revision
def revise_content(state: StudyState):

    count = state.get("revision_count", 0) + 1

    print(f"\n[NODE 5] Revision attempt {count}")

    return {
        "revision_count": count
    }


# NODE 6: Human approval
def human_approval(state: StudyState):

    print("\n[NODE 6] HUMAN APPROVAL REQUIRED")

    print("\nSTUDY NOTES:")
    print(state.get("study_notes", "Unavailable"))

    print("\nQUIZ:")
    print(state.get("quiz", "Unavailable"))

    print("\nACCURACY REVIEW:")
    print(state.get("review_report", "Unavailable"))

    print("\nA2A SPECIALIST REPORT:")
    print(state.get("specialist_feedback", "Not verified"))

    print("\nSPECIALIST STATUS:")
    print(state.get("specialist_status", "NOT VERIFIED"))

    if not state.get("evidence_found"):
        print("\nWARNING: Insufficient evidence.")

    elif (
        state.get("review_status") != "APPROVED"
        or state.get("specialist_status") != "PASS"
    ):
        print("\nWARNING: Unresolved verification issues.")
        print("Output cannot be released.")

    choice = input(
        "\nApprove output? (yes/no): "
    ).strip().lower()

    feedback = input(
        "Enter feedback (optional): "
    ).strip()

    return {
        "human_approved": choice == "yes",
        "human_feedback": feedback
    }


# NODE 7: Final output
def finalize_output(state: StudyState):

    print("\n[NODE 7] Finalizing workflow...")
    if state.get("workflow_status") == "PENDING_APPROVAL":
        return {"workflow_status": "PENDING_APPROVAL"}
    if not state.get("human_approved"):
        return {
            "workflow_status": "REJECTED",
            "final_output": ""
        }

    if (
        not state.get("evidence_found")
        or state.get("review_status") != "APPROVED"
        or state.get("specialist_status") != "PASS"
    ):
        return {
            "workflow_status": "ESCALATED",
            "final_output": ""
        }

    output = (
        "STUDY MATERIAL\n\n"
        + state.get("study_notes", "")
        + "\n\nQUIZ\n\n"
        + state.get("quiz", "")
        + "\n\nCITATION VERIFICATION REPORT\n\n"
        + state.get("specialist_feedback", "")
    )

    return {
        "workflow_status": "APPROVED",
        "final_output": output
    }


# ROUTING FUNCTIONS
def route_evidence(state: StudyState):

    if state.get("evidence_found"):
        return "run_agents"

    return "human_approval"


def route_review(state: StudyState):

    if state.get("review_status") == "APPROVED":
        return "verify_with_specialist"

    if state.get("revision_count", 0) < state.get(
        "max_revisions", 2
    ):
        return "revise_content"

    return "human_approval"


def route_specialist(state: StudyState):

    if state.get("specialist_status") == "PASS":
        return "human_approval"

    if state.get("specialist_status") == "ERROR":
        return "human_approval"

    if state.get("revision_count", 0) < state.get(
        "max_revisions", 2
    ):
        return "revise_content"

    return "human_approval"


# BUILD LANGGRAPH
def prepare_human_review(state):
    return {
        "human_approved": False,
        "workflow_status": "PENDING_APPROVAL"
    }
def build_graph(n8n_mode=False):

    graph = StateGraph(StudyState)

    graph.add_node("retrieve_evidence", retrieve_evidence)
    graph.add_node("run_agents", run_agents)
    graph.add_node("evaluate_review", evaluate_review)
    graph.add_node("verify_with_specialist", verify_with_specialist)
    graph.add_node("revise_content", revise_content)
    graph.add_node("human_approval",  prepare_human_review if n8n_mode else human_approval)
    graph.add_node("finalize_output", finalize_output)

    graph.add_edge(START, "retrieve_evidence")

    graph.add_conditional_edges(
        "retrieve_evidence",
        route_evidence,
        {
            "run_agents": "run_agents",
            "human_approval": "human_approval"
        }
    )

    graph.add_edge("run_agents", "evaluate_review")

    graph.add_conditional_edges(
        "evaluate_review",
        route_review,
        {
            "verify_with_specialist": "verify_with_specialist",
            "revise_content": "revise_content",
            "human_approval": "human_approval"
        }
    )

    graph.add_conditional_edges(
        "verify_with_specialist",
        route_specialist,
        {
            "revise_content": "revise_content",
            "human_approval": "human_approval"
        }
    )

    graph.add_edge("revise_content", "run_agents")
    graph.add_edge("human_approval", "finalize_output")
    graph.add_edge("finalize_output", END)

    return graph.compile()
