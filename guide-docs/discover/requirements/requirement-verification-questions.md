# Module 3a: Requirements Verification Questions

## Question 1: Error message when no asker provided
When the tool is called without an asker_id in _meta, what should the error message say?

A. "Missing asker_id in request metadata" (recommended)  
B. "Authentication required"  
C. "No asker provided"  
D. Other (please describe)

**Recommendation:** A - Clear and specific about what's missing and where.

**Reasoning:** The test checks that "asker" appears in the error message (case-insensitive). Option A is explicit for debugging while satisfying the test.

[Answer]:A

---

## Question 2: Return format for empty claims list
When an employee has no claims (or an unknown employee_id is used), should the tool return an empty list or an error?

A. Return an empty list [] (recommended)  
B. Return an error message  
C. Return {"claims": [], "message": "No claims found"}  
D. Other (please describe)

**Recommendation:** A - Consistent with the test expectation and standard API behavior.

**Reasoning:** The test `test_an_unknown_employee_gets_no_claims()` expects `claims_for("E999") == []`, so an empty list is correct.

[Answer]:A

---

## Question 3: Date field names in output
The CSV has `expense_date` and `submitted_on`. Should these field names stay as-is in the JSON output?

A. Yes, keep as expense_date and submitted_on (recommended)  
B. Rename to expenseDate and submittedOn (camelCase)  
C. Rename to date and submitted  
D. Other (please describe)

**Recommendation:** A - The test checks for `claim["expense_date"]`, so we must keep the CSV field names.

**Reasoning:** The test verifies specific field names including "expense_date". Changing them would break the test.

[Answer]:A

---

## Question 4: Handling decided_by field when empty
In the CSV, `decided_by` is empty for pending claims. How should this appear in the JSON?

A. Include the field with empty string value: "decided_by": "" (recommended)  
B. Include the field with null value: "decided_by": null  
C. Omit the field entirely from pending claims  
D. Other (please describe)

**Recommendation:** A - Keeps the data structure consistent and matches CSV format.

**Reasoning:** The test checks for field presence but doesn't validate decided_by specifically. Keeping all fields present makes the structure predictable.

[Answer]:A

---

## Question 5: CSV file error handling
If the expense_claims.csv file is missing or unreadable, should the tool fail or return an empty list?

A. Raise an error that the data file is missing (recommended)  
B. Return an empty list []  
C. Return a warning in the JSON  
D. Other (please describe)

**Recommendation:** A - A missing data file is a system configuration error, not a "no claims" situation.

**Reasoning:** If the CSV is missing, something is wrong with the deployment. Failing fast helps detect the problem. Normal "no claims" cases already return [].

[Answer]:A

---

## Assumptions

1. **CSV structure**: The expense_claims.csv file has the exact columns shown in the sample: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **Date format in CSV**: Dates in the CSV are already in YYYY-MM-DD format, so no parsing or conversion is needed.

3. **Amount format**: The amount field in the CSV is numeric (no currency symbols), and should be returned as-is (in rupees as stated in the description).

4. **Sort order**: "Newest first" means sorted by expense_date descending. If two claims have the same expense_date, their order doesn't matter (CSV order is acceptable).

5. **Tool registration**: Following the `search_handbook` pattern, the tool will use the `@mcp.tool()` decorator and return a JSON string (not a Python dict).

6. **Empty Pydantic model**: An empty Pydantic BaseModel with no fields will enforce that the tool accepts no arguments.

7. **Context parameter**: The `ctx: Context` parameter gives access to request metadata but doesn't appear in the tool's input schema that the AI model sees.
