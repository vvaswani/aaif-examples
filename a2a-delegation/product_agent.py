"""Product specialist, served over A2A on port 9001.

Uses Google ADK with OpenRouter.
"""

import logging
import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from mock_data import CATALOG

load_dotenv()
logging.basicConfig(level=logging.WARNING)

HOST = "127.0.0.1"
PORT = int(os.getenv("PORT", "9001"))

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


def get_plan(plan: str) -> dict:
    """Get the features and price of one plan.

    Args:
        plan: One of "starter", "pro", "enterprise".
    """
    return CATALOG.get(plan.lower(), {"error": f"unknown plan {plan}"})


def compare_plans(plan_a: str, plan_b: str) -> dict:
    """Compare two plans side by side.

    Args:
        plan_a: First plan name.
        plan_b: Second plan name.
    """
    return {
        plan_a: CATALOG.get(plan_a.lower(), {"error": f"unknown plan {plan_a}"}),
        plan_b: CATALOG.get(plan_b.lower(), {"error": f"unknown plan {plan_b}"}),
    }


# Create the ADK agent using OpenRouter
root_agent = Agent(
    name="product_agent",
    model=LiteLlm(
        model=model_id,
        api_key=api_key,
        api_base="https://openrouter.ai/api/v1",
        max_tokens=4096,
        temperature=0.2,
    ),
    description="Answers product questions: plan features, limits, SSO, seats, API rate limits and plan comparisons. Does not handle billing or refunds.",
    instruction="You are a product specialist. Answer only from your tools; if a fact is not in the catalog, say you don't know rather than guessing. If the question is about billing or invoices, say that you handle product questions only.",
    tools=[
        get_plan,
        compare_plans,
    ],
)

a2a_app = to_a2a(
    root_agent,
    host=HOST,
    port=PORT,
)


if __name__ == "__main__":
    import uvicorn

    logging.info(
        "Starting product agent on http://%s:%s",
        HOST,
        PORT,
    )

    uvicorn.run(
        a2a_app,
        host=HOST,
        port=PORT,
    )
