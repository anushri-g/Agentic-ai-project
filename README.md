# AI Study Material and Quiz Generator

## Assignment 2 – Multi-Agent Systems with RAG

**Developed by:** Anushri Gummanur

## Project Overview

The AI Study Material and Quiz Generator is a multi-agent system that generates structured study notes and multiple-choice questions from academic PDF documents using Retrieval-Augmented Generation (RAG).

The system uses collaborating AI agents, an independent citation verification specialist, automated workflow coordination and human approval to produce verified academic content. Approved study material is delivered through email using n8n automation.

## Objectives

- Generate study notes from academic documents.
- Generate multiple-choice questions with answers and explanations.
- Provide source and page-level citations.
- Detect unsupported information and citation conflicts.
- Coordinate multiple AI agents.
- Require human approval before releasing content.
- Automate email delivery.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Gemini API | Large language model |
| CrewAI | Multi-agent collaboration |
| LangGraph | Workflow orchestration and shared state |
| A2A Protocol | Independent specialist communication |
| ChromaDB | Vector database |
| Sentence Transformers | Document embeddings |
| PyMuPDF | PDF processing |
| FastAPI and Uvicorn | A2A specialist server |
| n8n | Workflow automation |
| Gmail SMTP | Email delivery |

## Agent Roles

### 1. Study Material Content Analyst

Retrieves and analyses relevant source passages to generate structured study notes with citations.

### 2. Quiz Creator

Generates multiple-choice questions, correct answers, explanations and supporting citations.

### 3. Academic Accuracy Reviewer

Reviews generated content for factual accuracy, unsupported claims, incorrect answers and citation errors.

### 4. Citation Verification Specialist

An independent agent running in a separate process that communicates using the A2A protocol and verifies citations against retrieved evidence.

## System Workflow

1. n8n triggers the Python application.
2. The PDF document is processed and divided into chunks.
3. Document embeddings are stored in ChromaDB.
4. Relevant passages are retrieved using semantic similarity.
5. CrewAI agents generate study notes and quiz questions.
6. The accuracy reviewer evaluates the generated content.
7. The independent A2A specialist verifies citations.
8. LangGraph routes conflicts through a bounded revision process.
9. Missing evidence or unresolved verification problems are escalated for human review.
10. The human reviews the generated content and approves or rejects it.
11. n8n records the result.
12. Approved and verified content is delivered through email.

## Project Structure

```text
AgenticAI project/
├── agents/
│   ├── content_analyst.py
│   ├── quiz_creator.py
│   ├── accuracy_reviewer.py
│   └── crew.py
├── a2a_server/
│   ├── server.py
│   ├── client.py
│   └── specialist.py
├── rag/
│   ├── document_loader.py
│   ├── chunking.py
│   ├── embeddings.py
│   └── retriever.py
├── workflow/
│   ├── graph.py
│   └── state.py
├── data/
│   └── metro_report.pdf
├── n8n/
│   └── study_material_workflow.json
├── evidence/
├── outputs/
├── main.py
├── n8n_runner.py
├── test_gemini.py
├── test_crew.py
├── test_graph.py
├── test_a2a.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

Create a Python virtual environment:

```powershell
python -m venv venv
```

Activate the environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and configure the Gemini API key:

```text
GEMINI_API_KEY=your_api_key_here
```

Install Node.js 22 LTS and n8n:

```powershell
npm install -g n8n
```

## Running the Application

### Terminal 1 – Start the A2A Specialist

```powershell
python -m a2a_server.server
```

### Terminal 2 – Start n8n

```powershell
n8n start
```

Open http://localhost:5678.

Import the exported workflow from the `n8n` folder. Update the Execute Command node with the local Python executable and project paths. Configure SMTP credentials and recipient email.

Execute the workflow, open the generated approval form URL and review the generated material.

Approved content that passes verification is delivered through email.

### Standalone Python Test

```powershell
python test_graph.py
```

Enter the PDF path and study topic when prompted.

## Sample Input

Document: `metro_report.pdf`

Topic: Bengaluru Metro scheduling and stakeholder management.

## Expected Output

- Structured study notes.
- Five multiple-choice questions.
- Correct answers and explanations.
- Source and page citations.
- Accuracy review report.
- Independent citation verification report.
- Human approval or rejection record.
- Email containing approved study material.

## Conflict Resolution

LangGraph evaluates the accuracy reviewer and specialist verdicts. When verification fails, the system can regenerate content using corrective feedback, subject to a maximum revision limit.

Missing evidence, unavailable specialists and unresolved conflicts prevent automatic release and require human review.

## Human-in-the-Loop

The generated content is presented to a human reviewer before delivery.

Email delivery requires both successful automated verification and explicit human approval. Rejected or ineligible content is not released.

## Testing and Evidence

The project demonstrates RAG retrieval, multi-agent collaboration, A2A communication, human approval, conflict escalation, n8n automation and real email delivery.

Execution screenshots and supporting evidence are maintained in the `evidence` folder.

## Security

API keys and SMTP credentials must not be committed to GitHub. Environment variables and n8n's credential management are used to protect secrets.

## Limitations

AI-generated content may contain errors despite automated verification. Human review remains essential. The application requires an active Gemini API connection and a running A2A specialist server.

## Conclusion

This project demonstrates the integration of Retrieval-Augmented Generation, collaborative AI agents, workflow orchestration, independent specialist communication and human-in-the-loop automation for academic content generation.