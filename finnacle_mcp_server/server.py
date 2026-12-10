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


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """Empty input model: this tool takes no arguments."""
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
    """Get expense claims for the calling employee.

    Input: none (this tool takes no arguments).

    Returns: a JSON list of expense claims, newest first. Each claim has:
    - claim_id (string): the claim reference, e.g. EXP-0033
    - employee_id (string): the employee who submitted it
    - expense_date (string, YYYY-MM-DD): when the expense occurred
    - vendor (string): who was paid
    - category (string): meal, local_conveyance, or client_entertainment
    - amount (number): the amount in rupees
    - status (string): approved or pending
    - decided_by (string): AUTO-001 for automatic approval, or empty for pending
    - submitted_on (string, YYYY-MM-DD): when the claim was submitted

    This tool returns only the claims of the employee who is asking.
    """
    # Read asker from request metadata
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("Missing asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read and filter CSV data
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        claims = [row for row in reader if row["employee_id"] == asker_id]
    
    # Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(claims, ensure_ascii=False)
