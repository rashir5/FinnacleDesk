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

1. **Architecture:** The chat interface calls `main.py` which calls `handle()` in `handler.py`. I created the Gemini interface and the code to search for the 5 most relevant handbook rules. This takes around 1 second to both encode the query and to search for it on ChromaDB. 

Module 3a
In module 3a i built server.py as MCP tool and the MCP server runs as a seperate process and it connects to mcp_runtime.py for each message, pasing the authenticated employee id . 

Module 3b :
 I built the LangGraph agent that loops between model_step (AI decides which tool) and tool_step (runs it), with a conditional edge stopping at 4 AI calls.

2. **Answer validation:** In `handbook_search.py`, I created `found_rule_ids()` which cross-references all the rule IDs provided in a response from Gemini with those which were in fact located. Even if Gemini invents a rule such as FIN-099, this will not be listed as a source. Only genuine rules, such as FIN-001, are successful in being listed as a source. The test `test_a_made_up_rule_is_never_shown_as_a_source` confirms this is functioning correctly.


3. **What cannot be done:**
 Module 3a
the tools accepts zero inputs so the AI cannot speciy an employee ID- identity comes only from system metadata that runtime sets
Module 3b:
I built the guard with regex \b[Ee]\d{3}\b that blocks other employee IDs before any AI call, and the agent enforces a 4-call maximum to prevent runaway costs.
Module 4: The claim decision is pure pythone code with no AI call, so text trying to give orders like pre-approved or pay noy cannot influence the approval.

Module 5: Links carry HMAC-SHA256 signatures so they can't be altered, and only first decision is recorded even if two clicks arrive at the same moment.


4. **API issues:** If Gemini is busy or has reached its API quota, `call_gemini()` will make 3 attempts with 1, 2 and then 4 seconds between each. If these all fail, it displays "I'm having trouble connecting right now." During my testing, this occurred when we reached our API quota.

5. **Model data:** Module 1 kept keys in `.env`. Module 2 uses the same `GEMINI_API_KEY` for both Gemini calls and embeddings.

Module 3a:
The employee identify comes from system metadata set by the runtime layer,never from the AI model or user input.

6. **Data handling:** 
   - Exponential back off pauses for 1, 2 and 4 seconds to allow the API to reset itself.
   - Rules are encoded and the 5 most relevant ones are identified via a cosine similarity search.
   - A set data structure is used within `found_rule_ids()` to allow for rapid cross-referencing and so spurious rule IDs are excluded.
   Module 3b:
   The agent uses a directed graph with fixed nodes and conditional routing so it can't loop forever, and the guard uses regex pattern matching to catch staff IDs before they reach the model.

   Module 4 : A set of vendor,date tuples makes duplicate detection and the decision table in csv lets limit change without redeploying code.

   Module 5: HMAC-SHA256 signatures prevent link altered, and guarded UPDATE with a status condition ensures the first click wins by checking rowcount without seperate reads.

7. **Cost and time:** The `@traceable` decorator uploads information regarding how many tokens have been used to LangSmith. Creating an index involved 12 encoding operations and was achieved in around 13 seconds. Around 1 second is also added per search before Gemini produces a response.
Module 4: The decide_claim() function costs zero tokens and runs in under 0.02 sec- only receipt reading uses AI.

8. **What was developed:** Module 1: Only `call_gemini()`. Module 2: `split_into_rules()` to analyse 12 rules; `search()` to search within ChromaDB; and `found_rule_ids()` to validate sources. Aside from this, downloading, storage and the user interface were already available.

Module 3a:
I built the claims tool with zero input security enforecement - all 7 tests pass, E017 sees only 1 claim, E012 sees only their 2 claims.

Module 3b:
I built guard.refusal_for() and the complete LangGraph agent with state management and routing - all 12 tests passed in 35 seconds.

Module 4: I built only decide_claim()with three rules in the claim_rules.py.

Module 5: I built four functions for signed approval links with HMAC-SHA256 signatures and first-click-wins logic using guarded UPDATE-the approval pages were given.