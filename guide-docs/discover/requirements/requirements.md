# Module 3a Requirements: The Claims Tool

## Goal
Give the AI agent access to an employee's expense claims through a secure MCP tool. The tool must enforce a critical security rule: an employee sees only their own claims, never someone else's, regardless of how the AI model phrases the request. This is the first tool for private data, establishing the pattern for all future tools.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims belonging to the employee who is asking (identified by their employee_id), sorted newest first by expense_date. Each claim includes all CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (in rupees), status, decided_by, and submitted_on (dates in YYYY-MM-DD format). If the employee has no claims, return an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims()` verifies that E017 sees only EXP-0033. `test_claims_come_newest_first()` checks that E012's claims are [EXP-0031, EXP-0027] in that order, all with employee_id E012. `test_each_claim_has_the_described_fields()` verifies all required fields are present with correct formats.

### FR2: No model-controlled inputs
The tool accepts zero input parameters. The AI model has no way to specify an employee_id or any other filter. This prevents prompt injection attacks where a user might ask "show me everyone's claims" or "get claims for E017".

**Test:** `test_the_tool_takes_no_inputs()` checks that the tool's input schema has no properties.

### FR3: Asker from system metadata only
The tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk sets in `mcp_runtime.py` when calling the tool. The asker never comes from the AI model's arguments. If `asker_id` is missing from the metadata, the tool raises an error that includes the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without meta and verifies it returns `isError=True` with "asker" in the message.

## Non-Functional Requirements

### NFR1: Use existing infrastructure
The tool follows the `search_handbook` pattern: decorated with `@mcp.tool()`, returns JSON as a string, and logs to stderr only (never prints to stdout, which would break the MCP protocol). Uses the pinned `mcp==1.30.0`.

### NFR2: Clear AI model description
The tool's docstring describes for the AI model what it returns (a JSON list of claims), the structure of each claim (all fields with their formats), and that it takes no input. This helps the model use the tool correctly and explain results to users.

## Guardrails

### G1: Security boundary at system level
The asker_id comes from the system (`mcp_runtime.py` sets it from the user's session), never from the AI model. Even if a malicious user crafts a prompt that tricks the model into trying to access another employee's data, the tool ignores any such attempt because it doesn't accept employee_id as an input.

**Enforcement:** The tool uses an empty Pydantic model (no fields) to validate inputs, ensuring the model cannot pass employee_id. The tool reads asker_id with `getattr(ctx.request_context.meta, "asker_id", None)` - only from the system-controlled metadata.

### G2: Fail on missing asker
If the metadata doesn't contain an asker_id (a configuration error or test scenario), the tool immediately raises an error rather than returning all claims or an empty list. This ensures the tool is always used with proper authentication context.

**Enforcement:** Check `if not asker_id: raise ValueError("Missing asker_id in request metadata")` before reading any data.

### G3: Data filtering at source
The tool reads the CSV and filters to `employee_id == asker_id` before sorting or returning. No claim from another employee enters the processing pipeline. Unknown employee IDs (like E999 in tests) naturally return an empty list since no rows match.

**Enforcement:** Use `if row["employee_id"] == asker_id` when reading the CSV. This guarantees the result contains only the asker's claims.

## Out of Scope
- Filtering claims by date range or status (Module 3b's agent will decide what to ask for)
- Updating or submitting claims (this is a read-only tool)
- Aggregating or summarizing claims (the AI model does that from the raw data)
- Pagination (the claims list is small enough to return fully)
- Access to other employees' claim counts or totals (privacy requirement)

## Testing Strategy
- **Unit tests:** `tests/test_module3a.py` calls the real MCP server through `mcp_runtime.py`, testing tool existence, data filtering, sorting, field structure, input schema, and error handling.
- **CLI verification:** `tools_check.py --as E017` and `--as E012` verify the tool returns only the specified employee's claims through the full MCP stack.
- **Code quality:** `check.py` runs formatting, linting, type checks, and system integration tests.

## Security Note
This tool establishes the security pattern for all future tools that access private data: **the system identifies who is asking; the model only decides what to ask for**. This separation prevents prompt injection attacks where a user manipulates the AI into accessing unauthorized data.
