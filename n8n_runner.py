
import os
import json
import traceback
from pathlib import Path
from contextlib import redirect_stdout
from datetime import datetime

PROJECT_DIR = Path(__file__).resolve().parent
os.chdir(PROJECT_DIR)


def main():
    try:
        import sys

        with redirect_stdout(sys.stderr):
            from workflow.graph import build_graph

            graph = build_graph(n8n_mode=True)

            initial_state = {
                "pdf_path": "data/metro_report.pdf",
                "topic": "Bengaluru Metro scheduling and stakeholder management",
                "max_revisions": 2,
                "revision_count": 0,
                "human_approved": False,
                "conflict_detected": False,
                "workflow_status": "STARTED"
            }

            result = graph.invoke(
                initial_state,
                config={"recursion_limit": 30}
            )

        eligible = (
            result.get("workflow_status") == "PENDING_APPROVAL"
            and result.get("evidence_found") is True
            and result.get("review_status") == "APPROVED"
            and result.get("specialist_status") == "PASS"
        )

        output = {
            "timestamp": datetime.now().isoformat(),
            "topic": initial_state["topic"],
            "status": (
                "PENDING_APPROVAL" if eligible
                else "ESCALATED"
            ),
            "eligible_for_release": eligible,
            "human_approved": False,
            "evidence_found": result.get("evidence_found", False),
            "conflict_detected": result.get("conflict_detected", False),
            "revision_count": result.get("revision_count", 0),
            "review_status": result.get("review_status", ""),
            "specialist_status": result.get("specialist_status", ""),
            "study_notes": result.get("study_notes", ""),
            "quiz": result.get("quiz", ""),
            "review_report": result.get("review_report", ""),
            "specialist_feedback": result.get("specialist_feedback", "")
        }

        print(json.dumps(output, ensure_ascii=True))

    except Exception as error:
        traceback.print_exc()

        print(json.dumps({
            "status": "ERROR",
            "eligible_for_release": False,
            "human_approved": False,
            "error": str(error)
        }))


if __name__ == "__main__":
    main()
