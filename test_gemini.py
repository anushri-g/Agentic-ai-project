
from dotenv import load_dotenv
from crewai import LLM
import os

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Connect to Gemini
llm = LLM(
    model="gemini/gemini-3.5-flash",
    api_key=api_key,
    temperature=0.2
)

# Test the connection
response = llm.call(
    messages=[
        {
            "role": "user",
            "content": "Explain what RAG means in two sentences."
        }
    ]
)

print("\nGEMINI RESPONSE:")
print(response)
