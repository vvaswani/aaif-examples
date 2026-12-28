
"""Billing specialist, served over A2A on port 9002.

Uses Google ADK with OpenRouter.
"""

import logging
import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from mock_data import INVOICES

load_dotenv()

logging.basicConfig(level=logging.WARNING)

HOST = "127.0.0.1"
PORT = int(os.getenv("PORT", "9002"))

# OpenRouter configuration
api_key = os.getenv("OPENROUTER_API_KEY")
if not api_key:
    raise RuntimeError("OPENROUTER_API_KEY is not set.")

# LiteLLM uses the openrouter/ prefix to select OpenRouter.
model_id = os.getenv("SPECIALIST_MODEL")
if not model_id:
    raise RuntimeError("SPECIALIST_MODEL is not set.")
if not model_id.startswith("openrouter/"):
    raise RuntimeError("SPECIALIST_MODEL must start with 'openrouter/'.")


def list_invoices(customer_id: str) -> list[dict]:
    """List all invoices for a customer.

    Args:
        customer_id: The customer identifier, e.g. "acme".
    """
    return [
        {"id": invoice_id, **invoice}
        for invoice_id, invoice in INVOICES.items()
        if invoice["customer"] == customer_id
    ]


def lookup_invoice(invoice_id: str) -> dict:
    """Look up a single invoice by ID.

    Args:
        invoice_id: The invoice ID, e.g. "INV-1001".
    """
    return INVOICES.get(
        invoice_id,
        {"error": f"{invoice_id} not found"},
    )


def request_refund(invoice_id: str, reason: str) -> str:
    """Queue a refund request for human approval.

    This never issues a refund itself.

    Args:
        invoice_id: The invoice to refund.
        reason: Why the refund is being requested.
    """
    if invoice_id not in INVOICES:
        return f"{invoice_id} not found"

    return (
        f"Refund request RF-{invoice_id[-4:]} "
        f"queued for human approval ({reason})."
    )


# Create the ADK agent using OpenRouter
root_agent = Agent(
    name="billing_agent",
    model=LiteLlm(
        model=model_id,
        api_key=api_key,
        api_base="https://openrouter.ai/api/v1",
        max_tokens=4096,
        temperature=0.2,
    ),
    description="Answers billing questions: invoices, duplicate or incorrect charges, payment status and refund requests. Does not answer product questions.",
    instruction="You are a billing support specialist. Use your tools to verify all billing facts. Never invent invoice details, payment status, or refund outcomes. When investigating duplicate charges, retrieve the customer's invoices and compare customer ID, amount, date, and plan. Two matching invoices are evidence of a possible duplicate, not proof that two separate payments were collected. Identify the invoice IDs and explain the evidence. Only request refunds when explicitly asked by the customer. Refund requests are always queued for human approval. You cannot issue refunds or claim that a refund has been completed. If the question is about product features or plans, say that you handle billing only.",
    tools=[
        list_invoices,
        lookup_invoice,
        request_refund,
    ],
)


# Expose the ADK agent over A2A
a2a_app = to_a2a(
    root_agent,
    host=HOST,
    port=PORT,
)


if __name__ == "__main__":
    import uvicorn

    logging.info(
        "Starting billing agent on http://%s:%s",
        HOST,
        PORT,
    )

    uvicorn.run(
        a2a_app,
        host=HOST,
        port=PORT,
    )
