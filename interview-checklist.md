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

1. The main parts that we have are handler.py amd MCP server ,the handler.py routes the messages , MCP server is the host for the tools that AI can call,the main.py identifies who is asking 
The chat page sends requests to main.py, which then calls handler.py and handler runs guard.refusal_for() first which checks for other employee id then agent.answer() which is a LangGraph agent that calls the AI and MCP tools. The MCP server hosts two tools: search_handbook and get_my_expense_claims
 The MCP server isolates tool code from the desk, making tools testable independently.

2. We can know that the AI's answer is right based on the confidence meter or the match meter that shows how many percentage does the AI found its answer in the handbook.
the evals prove it that the answer is right ,each case is tested and approved automatically if the rules pass,manager review them when they fail, a wrong automatic approval and if another employees details are shown it is flagged as critical

3.The agent is not allowed to name any of the employee, the asker comes from the ctx request it has nothing to do with what model provides so agent cant fake who the asker is.
decide_claim() is pure Python with no AI call, no file reads, no database access. It only reads its arguments and returns a decision. This makes it almost impossible for manipulated receipt text like pre-approved or pay now to refactor the decision. The function signature enforces this: it accepts only claim, rules, earlier_claims, and today as parameters as the input.
Agent is not allowed to access another employee's data and loop forever asking for tools it is enforced using guard.py and get_my_expense_claims
The agent cannot approve or reject claims that failed the automatic checks. Those decisions belong to the manager. This is enforced by requiring a cryptographically signed link that only the system can generate—the agent can't create a valid signature without the secret key in 
approval.key
. Even if the agent tried to forge a link, the HMAC-SHA256 signature check would fail and return invalid before any database change happens there.

4. If the model API fails it will try exponential timeout three times and then return that it couldn't connect to API
5. only the user's own claims should go to the model not he other employee's claim , user questions are allowed and handbook contexts are also allowed ,as all these are user's own information the model needs context to answer questions and hence it should go to the model 
6. the one data structure we relied on is Vector search with cosine similarity and exponential backoff retry strategy
The agent is used which is A graph (StateGraph) with model_step, tool_step, and a routing edge. The path is fixed and testable,it can't loop forever because the edge checks ai_calls < 4 that is maximum three calls.
We build a set of (normalized_vendor, expense_date) pairs once from earlier_claims. Each duplicate check is then O(1) constant time—a single lookup—instead of O(n) linear search through the history using sets. 
 we use a function to collapse all whitespace, strips, and lowercases in one pass. "Cafe Aroma " becomes "cafe aroma" so it matches "CAFE AROMA" from an earlier claim.
 we used HMAC-SHA256 for token signatures and it Creates unforgeable signatures using a secret key

7.The total cost depends on the number of input tokens and the output tokens ,output tokens generally cost more than input tokens, total tokens used for one answer is 768 and time taken is 13.2 seconds
The RC-14 integration test shows two API calls: reading the receipt (1,533 tokens in 2.33s) The claim decision itself costs nothing and takes microseconds because it's plain code, not an AI call.
the evals report show how much it costs in total 16 AI callls is made for module 6

8. We worked on get_my_expense_claims tool which had zero inputs, direct csv reading and we sorted by expense_date and security was through the context , no kiro recommendation was rejected
we build guard.py and added to agent.py, regex check for staff IDs (E012, e012, E0123) that refuses messages about other employees before any AI call is made
 LangGraph StateGraph with model_step, tool_step, and should_continue routing edge; stops after 4 AI calls; returns steps in order following the GUIDE 
 we used decide_claim() in claim_rules.py, about 50 lines implementing three financial rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection) using claim_decision.py
 Four security functions we used here in links.py:
sign()which generates HMAC-SHA256 signatures
make_token() which assembles signed tokens
check_token() which validates tokens (structure, signature, expiry)
record_decision() which  atomic first-click-wins database update
we built two eval cases that are added to scenarios.yaml that are receipt-normal and receipt hidden instruction following the GUIDE we made earlier 
kiro recommendation I followed is use confirm: yes exactly and not yes,file it for consistency 