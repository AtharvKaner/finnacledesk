"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


def _read_expense_claims(asker_id: str) -> list[dict]:
    """Read expense_claims.csv and return claims for the given employee, newest first.
    
    Returns a list of dictionaries with all CSV fields. Amount is converted to int.
    Sorted by expense_date descending (most recent expense first).
    """
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    claims = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                # Convert amount from string to int
                row["amount"] = int(row["amount"])
                claims.append(row)
    
    # Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    return claims


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool accepts no arguments."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. Returns a JSON list of the asker's expense claims, sorted by
    expense_date (newest first). Each claim has these fields:
    - claim_id: the claim's unique ID, for example "EXP-0033"
    - employee_id: the employee who submitted the claim, for example "E017"
    - expense_date: the date the expense occurred, in YYYY-MM-DD format
    - vendor: where the expense was incurred, for example "The Bay Leaf"
    - category: the expense type, for example "meal" or "local_conveyance"
    - amount: the claim amount in rupees, as a number (not a string)
    - status: "pending" or "approved"
    - decided_by: who approved the claim, or empty if still pending
    - submitted_on: when the claim was submitted, in YYYY-MM-DD format
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("No asker_id found in request context")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims = _read_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)
