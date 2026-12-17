
import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()


def verify_citations(content, evidence):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found")

    llm = LLM(
        model="gemini/gemini-3.5-flash-lite",
        api_key=api_key,
        temperature=0.1
    )

    prompt = f"""
You are an independent Academic Citation
Verification Specialist.

Your responsibility is to verify study notes
and quiz questions against retrieved evidence.

GENERATED CONTENT:
{content}

SOURCE EVIDENCE:
{evidence}

Perform the following checks:

1. Verify every source filename.
2. Verify every cited page number.
3. Identify unsupported factual claims.
4. Identify incorrect or fabricated citations.
5. Recommend corrections using only the evidence.
6. Flag missing evidence for human review.

Do not invent facts or citations.

Return your response in this format:

VERDICT: PASS or FAIL

CITATION ISSUES:
List all identified issues.

RECOMMENDED CORRECTIONS:
List required corrections.

HUMAN REVIEW REQUIRED:
YES or NO

If any citation cannot be verified,
return FAIL.
"""

    response = llm.call(
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return str(response)
