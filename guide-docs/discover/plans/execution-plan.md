# Module 3a Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py` - Add `get_my_expense_claims` tool
**Current state:** Has `search_handbook` tool; comment marks where to add the new tool

**Changes:**
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Define function `get_my_expense_claims(ctx: Context) -> str` decorated with `@mcp.tool()`
- Write docstring for the AI model describing:
  - What it returns: JSON list of expense claims for the calling employee
  - Each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
  - That it takes no input
- Read asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- If no asker_id, raise ValueError with "Missing asker_id in request metadata"
- Read `data/expense_claims.csv` using Python's csv.DictReader
- Filter rows where `row["employee_id"] == asker_id`
- Sort filtered claims by expense_date descending (newest first)
- Convert to list of dicts with all CSV fields
- Return as JSON string using `json.dumps(claims, ensure_ascii=False)`
- Log the call to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Testing:** Verified by all tests in `test_module3a.py`

---

## Files That Will Not Change

- `mcp_runtime.py` - Already passes asker_id in _meta
- `tests/test_module3a.py` - Locked test file
- `data/expense_claims.csv` - Test data
- `data/employees.csv` - Staff data
- `handler.py` - Module 3b will integrate the tool into the agent
- `finnacle_mcp_server/__init__.py` - Server package initialization
- `pyproject.toml` - Dependencies (mcp pinned at 1.30.0)

---

## Tests to Write

No additional tests required. The locked `tests/test_module3a.py` provides complete coverage:
- Tool existence
- Filtering to asker only (E017, E012)
- Newest first sorting
- All required fields present
- No inputs in schema
- Error on missing asker
- Empty list for unknown employee

If desired, additional tests can be added in a new file `tests/test_module3a_extra.py`, but the core requirements are fully tested.

---

## Order of Implementation

1. **First:** Define the empty Pydantic input model
   - Create `GetMyExpenseClaimsInput(BaseModel)` with no fields
   - This enforces that the tool accepts no arguments

2. **Second:** Implement the tool function structure
   - Decorator: `@mcp.tool()`
   - Signature: `get_my_expense_claims(ctx: Context) -> str`
   - Docstring: AI model description with all details
   - Return type: JSON string

3. **Third:** Implement asker identification
   - Read: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
   - Guard: `if not asker_id: raise ValueError(...)`
   - Log: `logger.info("get_my_expense_claims called by %s", asker_id)`

4. **Fourth:** Implement data reading and filtering
   - Open `data/expense_claims.csv` with csv.DictReader
   - Filter: `if row["employee_id"] == asker_id`
   - Collect matching claims into a list

5. **Fifth:** Implement sorting and return
   - Sort by: `key=lambda c: c["expense_date"], reverse=True`
   - Return: `json.dumps(claims, ensure_ascii=False)`

6. **Finally:** Run full verification
   - Run: `uv run pytest tests/test_module3a.py` (all tests pass)
   - Run: `uv run tools_check.py --as E017` (shows only EXP-0033)
   - Run: `uv run tools_check.py --as E012` (shows only E012's claims)
   - Run: `uv run check.py` (all checks pass)

---

## What We Will NOT Do

- Change how mcp_runtime.py passes asker_id (already works)
- Add filtering by date range, status, or category (future enhancement)
- Add pagination or limits (the claims list is small)
- Cache the CSV data (read fresh each time)
- Validate CSV structure or handle missing columns (assume correct format)
- Add update or delete operations (read-only tool)
- Create additional MCP tools (this module adds one tool only)
- Integrate with handler.py (Module 3b will add the agent that uses this tool)
