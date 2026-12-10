# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.The app has a chat UI, a Python server, a handler and a Gemini client. Each part has its own job, so it's easier to manage and debug.
1.3a) We have a chatbot connected to an MCP server. The MCP server has tools which the AI can use. We added a claims tool so employees can check their own expense claims.

2.We use RAG to make sure Gemini answers using the handbook instead of relying only on its own knowledge.we retrieve the relevant rules using vector similarity and validate the rule IDs before showing them as sources.any made up rules dont pass the citations thus get rejected
3.
4.when the gemini response fails the chatbot retries the calls with exponential backoff  for first 1 second then 2 then 3 and if still no response is reached then it returns an error
3.3a)The AI cannot check another employee's claims. The employee ID comes from the server, not from the user's message. Also, the claims tool does not accept any input from the AI.

5.We use dummy employee data for testing. API keys are stored in .env instead of being written directly in the code.
5.3a)We use dummy employee and claim data for testing. The employee ID is passed separately through MCP metadata, so the AI cannot change it or ask for another employee's data.

6.We use cosine similarity to find handbook rules that are closest in meaning to the question. We also use a Python set to check whether the rule IDs mentioned by Gemini actually exist in the retrieved results.


7.We track token usage, API cost and response time. LangSmith helps us monitor these things for each request.
7.3a)We use LangSmith to track token usage, cost and response time. The claims tool itself reads data from a CSV file, while Gemini is used to generate the final response.


8.3a)In Module 3a, I worked on the MCP claims tool, which allows employees to check their own expense claims. I used the given starter code, made changes in server.py and tested it with different employee IDs to make sure users could only see their own claims.
