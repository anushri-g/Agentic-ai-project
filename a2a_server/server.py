
import json
import asyncio
import uvicorn

from uuid import uuid4
from fastapi import FastAPI

from a2a.server.agent_execution import (
    AgentExecutor,
    RequestContext
)

from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore

from a2a.server.routes import (
    add_a2a_routes_to_fastapi,
    create_agent_card_routes,
    create_jsonrpc_routes
)

from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentSkill,
    Message,
    Part
)

from a2a_server.specialist import verify_citations


def create_response(text):

    message = Message(
        message_id=str(uuid4()),
        parts=[Part(text=text)]
    )

    role_field = Message.DESCRIPTOR.fields_by_name["role"]

    for value in role_field.enum_type.values:
        if value.name.endswith("AGENT"):
            message.role = value.number
            break

    return message


class CitationAgentExecutor(AgentExecutor):

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):

        print("\n[A2A] Request received!")

        try:
            request_text = context.get_user_input()
            payload = json.loads(request_text)

            content = payload["content"]
            evidence = payload["evidence"]

            print("[A2A] Verifying citations...")

            result = await asyncio.to_thread(
                verify_citations,
                content,
                evidence
            )

            response = create_response(result)

            await event_queue.enqueue_event(response)

            print("[A2A] Response sent successfully!")

        except Exception as error:

            print("[A2A] Error:", str(error))

            response = create_response(
                "VERDICT: FAIL\n"
                f"ERROR: {error}\n"
                "HUMAN REVIEW REQUIRED: YES"
            )

            await event_queue.enqueue_event(response)

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):

        raise NotImplementedError(
            "Cancellation is not supported."
        )


skill = AgentSkill(
    id="citation_verification",
    name="Academic Citation Verification",
    description=(
        "Verifies academic content against "
        "retrieved PDF evidence."
    ),
    tags=["academic", "citations", "verification"],
    examples=[
        "Verify study material citations",
        "Detect incorrect page references"
    ]
)


agent_card = AgentCard(
    name="Academic Citation Verification Specialist",
    description=(
        "Independent specialist for academic "
        "citation verification."
    ),
    version="1.0.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(
        streaming=False
    ),
    skills=[skill]
)


interface = agent_card.supported_interfaces.add()

interface.url = "http://127.0.0.1:8001/"
interface.protocol_binding = "JSONRPC"
interface.protocol_version = "1.0"


request_handler = DefaultRequestHandler(
    agent_executor=CitationAgentExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=agent_card
)


app = FastAPI(
    title="A2A Citation Specialist"
)


add_a2a_routes_to_fastapi(
    app,
    agent_card_routes=create_agent_card_routes(
        agent_card
    ),
    jsonrpc_routes=create_jsonrpc_routes(
        request_handler=request_handler,
        rpc_url="/"
    )
)


if __name__ == "__main__":

    print("=" * 50)
    print("A2A CITATION SPECIALIST SERVER")
    print("Running on http://127.0.0.1:8001")
    print("=" * 50)

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8001
    )
