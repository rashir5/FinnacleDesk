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


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.

    Input: None. This tool takes no parameters. The employee identity comes from authentication,
    not from the AI model.

    Returns: a JSON array of the employee's expense claims, sorted newest first by submission date.
    Each claim has these fields:
    - claim_id: the claim's unique ID (e.g., "EXP-0033")
    - employee_id: the employee who submitted the claim (e.g., "E017")
    - expense_date: when the expense occurred, as YYYY-MM-DD (e.g., "2026-12-07")
    - vendor: who was paid (e.g., "The Bay Leaf")
    - category: expense type (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: cost in rupees as a number (e.g., 4200)
    - status: claim status (e.g., "pending", "approved")
    - decided_by: who approved/rejected, or empty if pending (e.g., "AUTO-001" or "")
    - submitted_on: when the claim was submitted, as YYYY-MM-DD (e.g., "2026-12-08")

    If the employee has no claims, returns an empty array [].
    """
    # Step 4 & 5: Get asker_id from metadata and check it exists
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("This tool requires authentication. No asker_id provided.")
    
    # Step 6: Log the call
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 7: Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 8: Filter to only the asker's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 9: Sort by submitted_on, newest first (descending)
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 10: Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
