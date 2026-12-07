# FinnacleDesk

An AI-powered employee service desk for FinWorks Finance Policy that combines conversational AI with structured business workflows. Built as a teaching project following the G.U.I.D.E. AI-Software Development Practice methodology.

## Overview

FinnacleDesk helps employees with finance policy questions, expense claim submissions, and approval workflows. It uses Google's Gemini AI with tool-calling capabilities, integrated with a custom MCP (Model Context Protocol) server for secure, structured tool execution.

### Key Features

- **Conversational Interface**: Natural language chat powered by Google Gemini
- **Handbook Search**: Vector-based search across the FinWorks Finance Policy with verified citations
- **Receipt Processing**: AI-powered receipt reading and expense claim creation from photos
- **Business Rules Engine**: Automated expense claim validation and decision-making
- **Approval Workflow**: Secure manager approval links with signed tokens
- **MCP Integration**: Custom Model Context Protocol server for secure tool execution
- **LangGraph Agent**: Multi-step reasoning with tool calls and conversation history
- **LangSmith Tracing**: Complete observability of AI operations

## Architecture

```
┌─────────────┐
│   Web UI    │  Single-page chat interface (HTML/JS/CSS)
└──────┬──────┘
       │
┌──────▼──────┐
│  FastAPI    │  REST API server (main.py, handler.py)
└──────┬──────┘
       │
┌──────▼──────┐
│   Handler   │  Message routing, refusals, receipt flow
└──────┬──────┘
       │
┌──────▼──────┐
│  LangGraph  │  Agent with model and tool steps (agent.py)
│   Agent     │
└──┬───────┬──┘
   │       │
   │   ┌───▼──────────┐
   │   │ MCP Server   │  Custom tools (finnacle_mcp_server/)
   │   └──────────────┘
   │
┌──▼────────┐
│  Gemini   │  Google Gemini 2.0 Flash
└───────────┘
```

### Core Components

- **main.py**: FastAPI web server and API routes
- **handler.py**: Message handler orchestrating refusals, receipts, and agent calls
- **agent.py**: LangGraph StateGraph with model and tool steps
- **guard.py**: Business guardrails and refusal logic
- **handbook_search.py**: ChromaDB vector search for policy documents
- **receipt_flow.py**: Receipt reading and claim confirmation workflow
- **receipt_reader.py**: AI-powered receipt text extraction
- **claim_decision.py**: Business rules engine for claim validation
- **claim_rules.py**: Policy rules for expense claim approval
- **approvals.py**: Secure manager approval link generation and verification
- **claims_store.py**: SQLite persistence for expense claims
- **mcp_runtime.py**: MCP session management with thread pool
- **model_tools.py**: Gemini API helpers for tool calling

## Technology Stack

- **Python 3.12+**: Core language
- **FastAPI**: Web server and API framework
- **Google Gemini 2.0 Flash**: AI model with tool-calling
- **LangGraph 1.2.16**: Agent framework with state graphs
- **MCP 1.30.0**: Model Context Protocol for tool execution
- **ChromaDB 1.5.9**: Vector database for semantic search
- **SQLite**: Claims and approval persistence
- **LangSmith**: Tracing and observability
- **UV**: Fast Python package manager

## Project Structure

```
FinnacleDesk/
├── main.py                    # FastAPI server and routes
├── handler.py                 # Message handling orchestration
├── agent.py                   # LangGraph agent (model + tool steps)
├── guard.py                   # Business guardrails
├── handbook_search.py         # Vector search with ChromaDB
├── receipt_flow.py            # Receipt reading workflow
├── receipt_reader.py          # AI receipt text extraction
├── claim_decision.py          # Business rules engine
├── claim_rules.py             # Expense policy rules
├── approvals.py               # Manager approval workflow
├── approval_pages.py          # Approval web pages
├── claims_store.py            # SQLite persistence
├── mcp_runtime.py             # MCP session management
├── model_tools.py             # Gemini API helpers
├── gemini_client.py           # Gemini client setup
├── build_index.py             # Handbook index builder
├── check.py                   # Setup validation
├── ask.py                     # CLI test tool
├── pyproject.toml             # Dependencies
├── .env.example               # Environment template
├── SETUP.md                   # Setup instructions
│
├── finnacle_mcp_server/       # Custom MCP server
│   ├── server.py              # Tool definitions
│   ├── __init__.py
│   └── __main__.py
│
├── ui/                        # Chat web interface
│   ├── index.html
│   ├── assets/
│   └── README.md
│
├── data/                      # Data files
│   ├── employees.csv          # Employee records
│   ├── expense_claims.csv     # Claim history
│   ├── rule_card.csv          # Expense policy rules
│   ├── claims.db              # Claims database (created)
│   └── approval.key           # Signing key (created)
│
├── handbook/                  # Policy documents
│   └── finance-policy.md      # Downloaded from Google Docs
│
├── chroma_data/               # Vector index (created by build_index.py)
│
├── tests/                     # Test suite
│   ├── test_module3a.py       # MCP tools tests
│   ├── test_module3b.py       # Agent tests
│   ├── test_module4.py        # Receipt flow tests
│   ├── test_module5.py        # Approvals tests
│   └── test_module6.py        # Guardrails tests
│
├── guide-docs/                # G.U.I.D.E. documentation
│   ├── audit.md               # Development audit trail
│   ├── guide-state.md         # Current stage
│   ├── discover/              # Requirements and plans
│   └── build/                 # Code generation plans
│
├── guide-history/             # Historical module docs
│   ├── module-1/
│   ├── module-2/
│   └── ...
│
└── checklists/                # Module checklists
    ├── module-1.md
    ├── module-2.md
    └── ...
```

## Getting Started

### Prerequisites

- Python 3.12 or higher
- UV package manager ([installation guide](https://docs.astral.sh/uv/getting-started/installation/))
- Google Gemini API key ([get one here](https://aistudio.google.com/app/apikey))
- LangSmith API key ([get one here](https://smith.langchain.com/settings))

### Installation

1. **Clone the repository** (or navigate to the project):
   ```bash
   cd /path/to/FinnacleDesk
   ```

2. **Create environment file**:
   ```bash
   cp .env.example .env
   ```

3. **Configure API keys** in `.env`:
   ```env
   GEMINI_API_KEY=your_gemini_key_here
   LANGSMITH_API_KEY=your_langsmith_key_here
   LANGSMITH_TRACING=true
   LANGSMITH_PROJECT=finnacledesk
   APP_NOW=2026-12-09T14:45:00+05:30
   ```

4. **Install dependencies**:
   ```bash
   uv sync
   ```

5. **Build the handbook index**:
   ```bash
   uv run build_index.py
   ```

6. **Verify setup**:
   ```bash
   uv run check.py
   ```

7. **Start the server**:
   ```bash
   uv run main.py
   ```

8. **Open the chat interface**:
   ```
   http://127.0.0.1:8000
   ```

### Quick Test

Test from the command line:
```bash
uv run ask.py "What is my meal limit?" --as E012
```

Continue a conversation:
```bash
uv run ask.py "What about travel?" --as E012 --continue
```

## Module Structure

FinnacleDesk is built through six progressive modules, each adding capabilities:

### Module 1: Basic Chat
- FastAPI server with static file serving
- Employee list from CSV
- Simple Gemini chat integration
- LangSmith tracing

### Module 2: Handbook Search
- ChromaDB vector index for policy documents
- Semantic search with Gemini embeddings
- Citation extraction and confidence scoring
- Google Docs integration

### Module 3a: MCP Tools
- Custom MCP server with FastMCP
- `search_handbook` tool for policy queries
- `get_my_expense_claims` tool for claim lookup
- Tool input validation

### Module 3b: LangGraph Agent
- LangGraph StateGraph with model and tool nodes
- Multi-step reasoning loop
- Token usage tracking
- Conversation history management

### Module 4: Receipt Processing
- AI-powered receipt reading from photos
- Expense claim creation workflow
- Interactive confirmation/correction
- Automated claim decision engine
- Business rules for policy validation
- SQLite persistence

### Module 5: Manager Approvals
- Secure approval links with HMAC signing
- Time-limited tokens (48 hours)
- One-time decision enforcement
- Manager approval pages
- Email integration

### Module 6: Business Guardrails
- Pre-AI refusal logic
- Out-of-scope detection
- Escalation workflows
- Edge case handling

## API Reference

### GET `/api/employees`

Returns the employee list for the "Who am I" dropdown.

**Response:**
```json
[
  {
    "employee_id": "E012",
    "name": "Rohan Gupta",
    "title": "Senior Software Engineer",
    "department": "Engineering",
    "location": "Mumbai",
    "grade": "3"
  }
]
```

### POST `/api/chat`

Handles chat messages from the UI.

**Request:**
```json
{
  "message": "What is my meal limit?",
  "employee_id": "E012",
  "history": [
    { "role": "user", "text": "Hello" },
    { "role": "assistant", "text": "Hello! I'm FinnacleDesk..." }
  ],
  "image": null,
  "image_mime": null
}
```

**Response:**
```json
{
  "reply": "Your meal limit for Grade 3 is ₹2,500 per meal (FIN-001).",
  "steps": [
    {
      "kind": "tool",
      "tool": "search_handbook",
      "input": "meal limit for Grade 3",
      "output": "Found 3 passages"
    },
    {
      "kind": "ai",
      "model": "gemini-2.0-flash-exp",
      "tokens": 423
    }
  ],
  "sources": [
    {
      "rule_id": "FIN-001",
      "title": "Meal Allowance by Grade",
      "text": "Grade 3 employees: ₹2,500 per meal...",
      "score": 0.87
    }
  ],
  "confidence": "verified",
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1245,
    "output_tokens": 87,
    "total_tokens": 1332,
    "seconds": 2.34
  }
}
```

**Fields:**
- `reply`: The assistant's response (required)
- `steps`: Array of processing steps (tool calls, AI calls, refusals)
- `sources`: Handbook citations with rule IDs, text, and relevance scores
- `confidence`: `"verified"` (score ≥0.7), `"partial"` (0.5-0.7), or `"low"` (<0.5)
- `usage`: Token counts and timing
- `claim_id`: ID of a newly created claim (Module 4)
- `claim`: Full claim object for confirmation (Module 4)
- `choices`: Interactive buttons for the UI (Module 4)
- `refusal`: Refusal reason for out-of-scope questions (Module 6)

### GET `/approve?t=<token>`

Manager approval page (Module 5). Token format: `claim_id.decision.expiry.signature`

## MCP Tools

The agent has access to these tools through the custom MCP server:

### `search_handbook`

Searches the FinWorks Finance Policy handbook.

**Input:**
- `question` (string, 1-500 chars): The policy question

**Returns:**
JSON list of up to 5 passages with `rule_id`, `title`, `text`, `source`, and `score` (0-1).

### `get_my_expense_claims`

Retrieves expense claims for the current employee.

**Input:**
- None (empty object)

**Returns:**
JSON list of claims with `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`, and `status_words`.

## Business Rules

Expense claims are validated against policy rules defined in `data/rule_card.csv`:

- **Meal limits**: ₹2,500 (Grade 3), ₹2,000 (Grade 2), ₹1,500 (Grade 1)
- **Travel modes**: Air/rail/taxi based on distance and grade
- **Hotel limits**: ₹8,000 (Grade 3), ₹6,000 (Grade 2), ₹4,500 (Grade 1)
- **Receipt requirements**: Required for meals ≥₹1,000, all travel, all hotels
- **Weekend rules**: No weekend expenses except business travel
- **Future date rules**: Claims must be for past dates (using APP_NOW)

Claims are auto-approved when they meet all rules, sent for manager review when borderline, or auto-rejected when they clearly violate policy.

## Development

### Running Tests

Run the full test suite:
```bash
uv run pytest
```

Run a specific module's tests:
```bash
uv run pytest tests/test_module4.py
```

Run with coverage:
```bash
uv run pytest --cov
```

### Validation

Check configuration and functionality:
```bash
uv run check.py
```

This validates:
- Environment variables
- API keys
- Gemini connectivity
- Handbook index
- Chat API endpoint
- Database schema

### Development Workflow

FinnacleDesk follows the **G.U.I.D.E. AI-SDP** (Goals, Understanding, Integrate, Deliver, Evaluate) methodology:

1. **Discover Phase**: Requirements and execution planning
2. **Build Phase**: Code generation with checkboxes
3. **Deploy Phase**: Testing, audit trail, and commit

All development documentation is tracked in `guide-docs/` with complete audit trails in `audit.md`.

### Code Style

- Use `127.0.0.1` instead of `localhost` throughout the codebase
- Keep secrets in `.env` and never commit them
- Write docstrings for all public functions
- Follow the existing patterns in model_tools.py for Gemini interactions
- Use proper type hints (Python 3.12+ syntax)

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | Yes |
| `LANGSMITH_API_KEY` | LangSmith tracing API key | Yes |
| `LANGSMITH_TRACING` | Enable tracing (`true`/`false`) | Yes |
| `LANGSMITH_PROJECT` | LangSmith project name | Yes |
| `APP_NOW` | Business "current time" for date rules | Yes |

### APP_NOW

The desk uses `APP_NOW` from `.env` as the current time for all business logic. This allows testing time-dependent rules (weekends, future dates) without changing the system clock.

Format: ISO 8601 with timezone, e.g., `2026-12-09T14:45:00+05:30`

## Observability

### LangSmith Tracing

Every chat request is traced in LangSmith with:
- Complete conversation history
- Tool calls and responses
- Token usage per step
- Timing information
- Error details

View traces at: https://smith.langchain.com

### Logging

The application logs to stdout with structured messages:
- INFO: Normal operations (requests, tool calls, decisions)
- WARNING: Recoverable issues (missing data, retries)
- ERROR: Failures requiring attention

Noisy HTTP libraries (httpx, httpcore) are set to WARNING level.

## Security

- **API keys**: Stored in `.env` and never committed (see `.gitignore`)
- **Approval tokens**: Signed with HMAC-SHA256 using `data/approval.key`
- **Employee isolation**: Tools never accept employee IDs; they use the authenticated context
- **Input validation**: All tool inputs validated with Pydantic
- **SQL injection protection**: Parameterized queries throughout
- **Image validation**: Only PNG/JPEG/WebP accepted, with size limits

## Limitations

- **Single-user mode**: No authentication; employee ID selected in UI dropdown
- **In-memory conversations**: History not persisted across server restarts
- **Local file storage**: SQLite and ChromaDB for persistence
- **No email sending**: Approval links shown in UI only
- **Fixed business time**: Uses APP_NOW instead of real clock

## Troubleshooting

### Common Issues

**"FAIL: Missing .env settings"**
- Ensure `.env` file exists with all required variables

**"FAIL: Gemini test call failed"**
- Verify GEMINI_API_KEY is correct
- Check internet connectivity
- Confirm API key is enabled in Google AI Studio

**"FAIL: Handbook index not found"**
- Run `uv run build_index.py` to build the index

**"Module not found" errors**
- Run `uv sync` to install dependencies
- Always use `uv run` prefix for commands

**Port 8000 already in use**
- Stop other servers on port 8000
- Or change the port in `main.py` (line with `uvicorn.run()`)

**ChromaDB warnings at startup**
- Informational only; server will start
- Build index to enable handbook search

### Debug Mode

Enable detailed logging by setting the log level in `main.py`:
```python
logging.basicConfig(level=logging.DEBUG, ...)
```

## Contributing

This is a teaching project following the G.U.I.D.E. AI-SDP methodology. The codebase demonstrates:

- Clean separation between AI and business logic
- Structured tool calling with MCP
- Production-grade error handling
- Comprehensive testing
- Full traceability

Refer to `guide-docs/` for the complete development history and decision audit trail.

## License

Powered by DeployProAI. All rights reserved.

## Resources

- **Google Gemini**: https://ai.google.dev
- **LangSmith**: https://smith.langchain.com
- **MCP Documentation**: https://modelcontextprotocol.io
- **LangGraph**: https://langchain-ai.github.io/langgraph
- **FastAPI**: https://fastapi.tiangolo.com
- **ChromaDB**: https://www.trychroma.com
- **UV**: https://docs.astral.sh/uv

## Support

For questions about the G.U.I.D.E. AI-SDP methodology or FinnacleDesk implementation:

1. Check `SETUP.md` for setup issues
2. Review `guide-docs/` for design decisions
3. See module checklists in `checklists/`
4. Check test cases in `tests/` for usage examples

---

Built using the G.U.I.D.E. AI-Software Development Practice methodology.
