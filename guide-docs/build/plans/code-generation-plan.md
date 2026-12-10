# Module 3a: Code Generation Plan

## Step 1: Add imports and empty Pydantic model
- [x] Add `import csv` at the top of server.py (after other imports)
- [x] Add `from pathlib import Path` if not already present
- [x] Below the existing `SearchHandbookInput` class, create `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Add docstring: "Empty input model: this tool takes no arguments."

## Step 2: Define the tool function with decorator and signature
- [x] Below the comment "# Module 3a: add the get_my_expense_claims tool below this line."
- [x] Add decorator: `@mcp.tool()`
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model:
  - First line: "Get expense claims for the calling employee."
  - Input section: "Input: none (this tool takes no arguments)."
  - Returns section: "Returns: a JSON list of expense claims, newest first. Each claim has:"
  - List all fields with formats: claim_id (string), employee_id (string), expense_date (YYYY-MM-DD), vendor (string), category (string), amount (number in rupees), status (string), decided_by (string, may be empty), submitted_on (YYYY-MM-DD)

## Step 3: Read and validate asker_id
- [x] Read asker from meta: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Guard clause: `if not asker_id: raise ValueError("Missing asker_id in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

## Step 4: Read and filter CSV data
- [x] Define CSV path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read CSV: `with open(csv_path, "r", encoding="utf-8") as f: reader = csv.DictReader(f)`
- [x] Filter rows: `claims = [row for row in reader if row["employee_id"] == asker_id]`
- [x] This collects all matching claims into a list

## Step 5: Sort and return as JSON
- [x] Sort by expense_date descending: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [x] Return as JSON string: `return json.dumps(claims, ensure_ascii=False)`

## Step 6: Run unit tests
- [x] Run: `uv run pytest tests/test_module3a.py -v`
- [x] Verify: All 7 tests pass

## Step 7: Verify with tools_check.py - E017
- [x] Run: `uv run tools_check.py --as E017`
- [x] Verify output shows: "Claims for E017: 1"
- [x] Verify JSON contains only EXP-0033
- [x] Verify employee_id in the claim is E017

## Step 8: Verify with tools_check.py - E012
- [x] Run: `uv run tools_check.py --as E012`
- [x] Verify output shows: "Claims for E012: 2"
- [x] Verify JSON contains EXP-0031 and EXP-0027 in that order (newest first)
- [x] Verify both claims have employee_id E012

## Step 9: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify: All checks pass
- [x] If any fail, fix the issues and re-run

## Step 10: Write test report
- [x] Document test results with actual output quotes
- [x] Summarize: all tests pass, tools_check shows correct filtering, check.py passes
- [x] Note the security pattern: system controls who is asking, model only controls what to ask for
