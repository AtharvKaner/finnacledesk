# FinnacleDesk Architecture

This document provides visual architecture diagrams for the FinnacleDesk system.

## System Overview

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Web UI<br/>index.html]
        CLI[CLI Tool<br/>ask.py]
    end

    subgraph "API Layer"
        API[FastAPI Server<br/>main.py]
        Routes[API Routes<br/>/api/chat<br/>/api/employees<br/>/approve]
    end

    subgraph "Handler Layer"
        Handler[Message Handler<br/>handler.py]
        Guard[Business Guardrails<br/>guard.py]
        Receipt[Receipt Flow<br/>receipt_flow.py]
    end

    subgraph "Agent Layer"
        LangGraph[LangGraph Agent<br/>agent.py]
        ModelStep[Model Step]
        ToolStep[Tool Step]
        Router{Route}
    end

    subgraph "MCP Layer"
        Runtime[MCP Runtime<br/>mcp_runtime.py]
        MCPServer[MCP Server<br/>finnacle_mcp_server]
        SearchTool[search_handbook]
        ClaimsTool[get_my_expense_claims]
    end

    subgraph "AI Layer"
        Gemini[Google Gemini<br/>2.0 Flash]
        ModelTools[Model Tools<br/>model_tools.py]
    end

    subgraph "Data Layer"
        HandbookSearch[Handbook Search<br/>handbook_search.py]
        ChromaDB[(ChromaDB<br/>Vector Index)]
        ClaimsStore[Claims Store<br/>claims_store.py]
        SQLite[(SQLite<br/>claims.db)]
        CSV[(CSV Files<br/>employees.csv<br/>rule_card.csv)]
    end

    subgraph "Business Logic"
        ClaimDecision[Claim Decision<br/>claim_decision.py]
        ClaimRules[Claim Rules<br/>claim_rules.py]
        Approvals[Approvals<br/>approvals.py]
        ReceiptReader[Receipt Reader<br/>receipt_reader.py]
    end

    subgraph "External Services"
        LangSmith[LangSmith<br/>Tracing]
        GoogleDocs[Google Docs<br/>Handbook Source]
    end

    UI --> API
    CLI --> Handler
    API --> Routes
    Routes --> Handler
    
    Handler --> Guard
    Handler --> Receipt
    Handler --> Runtime
    
    Runtime --> LangGraph
    LangGraph --> ModelStep
    ModelStep --> Router
    Router -->|Has Tool Calls| ToolStep
    Router -->|Done| Handler
    ToolStep --> ModelStep
    
    ModelStep --> ModelTools
    ModelTools --> Gemini
    
    ToolStep --> MCPServer
    MCPServer --> SearchTool
    MCPServer --> ClaimsTool
    
    SearchTool --> HandbookSearch
    HandbookSearch --> ChromaDB
    
    ClaimsTool --> ClaimsStore
    ClaimsStore --> SQLite
    
    Receipt --> ReceiptReader
    ReceiptReader --> Gemini
    Receipt --> ClaimDecision
    ClaimDecision --> ClaimRules
    ClaimDecision --> ClaimsStore
    ClaimDecision --> Approvals
    
    Handler --> CSV
    Approvals --> SQLite
    
    Gemini -.-> LangSmith
    LangGraph -.-> LangSmith
    ChromaDB -.->|Build Index| GoogleDocs

    classDef clientLayer fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef apiLayer fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef handlerLayer fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef agentLayer fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef mcpLayer fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef aiLayer fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    classDef dataLayer fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    classDef businessLayer fill:#ede7f6,stroke:#311b92,stroke-width:2px
    classDef externalLayer fill:#efebe9,stroke:#3e2723,stroke-width:2px

    class UI,CLI clientLayer
    class API,Routes apiLayer
    class Handler,Guard,Receipt handlerLayer
    class LangGraph,ModelStep,ToolStep,Router agentLayer
    class Runtime,MCPServer,SearchTool,ClaimsTool mcpLayer
    class Gemini,ModelTools aiLayer
    class HandbookSearch,ChromaDB,ClaimsStore,SQLite,CSV dataLayer
    class ClaimDecision,ClaimRules,Approvals,ReceiptReader businessLayer
    class LangSmith,GoogleDocs externalLayer
```

## Request Flow: Chat Message

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant FastAPI
    participant Handler
    participant Guard
    participant MCP Runtime
    participant Agent
    participant Gemini
    participant MCP Server
    participant ChromaDB
    participant LangSmith

    User->>UI: Type message
    UI->>FastAPI: POST /api/chat
    FastAPI->>Handler: handle(message, employee_id)
    
    Handler->>Guard: refusal_for(message)
    Guard-->>Handler: None (not refused)
    
    Handler->>MCP Runtime: run_with_mcp(agent.answer)
    
    activate MCP Runtime
    MCP Runtime->>Agent: answer(session, text, asker_id)
    
    activate Agent
    Agent->>Gemini: call_model(messages, tools)
    Gemini-->>LangSmith: Trace AI call
    Gemini-->>Agent: Response with tool_calls
    
    Agent->>MCP Server: call_tool("search_handbook")
    MCP Server->>ChromaDB: search(question)
    ChromaDB-->>MCP Server: passages
    MCP Server-->>Agent: JSON results
    
    Agent->>Gemini: call_model(with tool results)
    Gemini-->>LangSmith: Trace AI call
    Gemini-->>Agent: Final response
    deactivate Agent
    
    Agent-->>MCP Runtime: response dict
    deactivate MCP Runtime
    
    MCP Runtime-->>Handler: response
    Handler->>Handler: add_citations(response)
    Handler-->>FastAPI: JSON response
    FastAPI-->>UI: 200 OK
    UI-->>User: Display response
```

## Request Flow: Receipt Upload

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant FastAPI
    participant Handler
    participant ReceiptFlow
    participant ReceiptReader
    participant Gemini
    participant ClaimDecision
    participant ClaimRules
    participant ClaimsStore
    participant SQLite

    User->>UI: Upload receipt photo
    UI->>FastAPI: POST /api/chat (with image)
    FastAPI->>Handler: handle(message, image, employee_id)
    
    Handler->>ReceiptFlow: start_claim(image, employee_id)
    
    activate ReceiptFlow
    ReceiptFlow->>ReceiptReader: read_receipt(image_base64)
    ReceiptReader->>Gemini: Extract vendor, date, amount
    Gemini-->>ReceiptReader: Structured data
    ReceiptReader-->>ReceiptFlow: receipt_data
    
    ReceiptFlow->>ReceiptFlow: Format confirmation
    ReceiptFlow-->>Handler: Waiting claim response
    deactivate ReceiptFlow
    
    Handler-->>FastAPI: JSON with claim, choices
    FastAPI-->>UI: Display confirmation
    UI-->>User: "Yes, file it" or "Cancel"
    
    User->>UI: Click "Yes, file it"
    UI->>FastAPI: POST /api/chat ("Yes, file it")
    FastAPI->>Handler: handle("Yes, file it", employee_id)
    
    Handler->>ReceiptFlow: confirm_or_correct("Yes, file it")
    
    activate ReceiptFlow
    ReceiptFlow->>ClaimDecision: decide_claim(claim_data)
    ClaimDecision->>ClaimRules: decide_claim(claim)
    ClaimRules-->>ClaimDecision: decision + reason
    ClaimDecision-->>ReceiptFlow: decision
    
    ReceiptFlow->>ClaimsStore: insert_claim(claim)
    ClaimsStore->>SQLite: INSERT claim
    SQLite-->>ClaimsStore: claim_id
    ClaimsStore-->>ReceiptFlow: claim_id
    
    ReceiptFlow-->>Handler: Filed confirmation
    deactivate ReceiptFlow
    
    Handler-->>FastAPI: JSON response
    FastAPI-->>UI: Display success
    UI-->>User: "Claim EXP-0042 filed"
```

## LangGraph Agent State Machine

```mermaid
stateDiagram-v2
    [*] --> Initialize: User message arrives
    
    Initialize --> ModelStep: Create initial state
    
    ModelStep --> CheckAICalls: Model called
    
    CheckAICalls --> ToolStep: Has tool_calls AND\nai_calls < MAX_AI_CALLS
    CheckAICalls --> End: No tool_calls OR\nai_calls >= MAX_AI_CALLS
    
    ToolStep --> ModelStep: Tool results added
    
    End --> [*]: Return response
    
    note right of Initialize
        State initialized with:
        - messages: [user message]
        - steps: []
        - tool_results: []
        - ai_calls: 0
        - tokens: 0
    end note
    
    note right of ModelStep
        1. Call Gemini with tools
        2. Increment ai_calls
        3. Add tokens to totals
        4. Add AI step
        5. Store tool_calls if any
    end note
    
    note right of ToolStep
        1. For each tool call:
           - Call MCP server
           - Store tool result
           - Add tool step
        2. Format as tool responses
        3. Add to messages
    end note
```

## Module Dependencies

```mermaid
graph LR
    subgraph "Module 1: Basic Chat"
        M1A[FastAPI Server]
        M1B[Gemini Client]
        M1C[Employee CSV]
        M1D[LangSmith Tracing]
    end
    
    subgraph "Module 2: Handbook Search"
        M2A[ChromaDB Index]
        M2B[Handbook Search]
        M2C[Citations]
        M2D[Google Docs Download]
    end
    
    subgraph "Module 3a: MCP Tools"
        M3A[MCP Server]
        M3B[search_handbook Tool]
        M3C[get_my_expense_claims Tool]
    end
    
    subgraph "Module 3b: LangGraph Agent"
        M3D[LangGraph StateGraph]
        M3E[Model Step]
        M3F[Tool Step]
        M3G[State Management]
    end
    
    subgraph "Module 4: Receipts"
        M4A[Receipt Reader]
        M4B[Receipt Flow]
        M4C[Claim Decision]
        M4D[Claim Rules]
        M4E[Claims Store]
        M4F[SQLite DB]
    end
    
    subgraph "Module 5: Approvals"
        M5A[Approval Links]
        M5B[HMAC Signing]
        M5C[Approval Pages]
        M5D[Link Verification]
    end
    
    subgraph "Module 6: Guardrails"
        M6A[Guard Module]
        M6B[Refusal Logic]
        M6C[Out-of-Scope Detection]
    end

    M1A --> M1B
    M1A --> M1C
    M1B --> M1D
    
    M2A --> M2D
    M2B --> M2A
    M1B --> M2B
    
    M3A --> M3B
    M3A --> M3C
    M3B --> M2B
    M3C --> M4E
    
    M3D --> M3E
    M3D --> M3F
    M3E --> M1B
    M3F --> M3A
    M1A --> M3D
    
    M4A --> M1B
    M4B --> M4A
    M4B --> M4C
    M4C --> M4D
    M4C --> M4E
    M4E --> M4F
    M4B --> M5A
    
    M5A --> M5B
    M5A --> M4E
    M5C --> M5D
    M5D --> M5B
    M1A --> M5C
    
    M6A --> M6B
    M6A --> M6C
    M1A --> M6A
    M6B --> M4E

    classDef module1 fill:#e1f5ff,stroke:#01579b
    classDef module2 fill:#f3e5f5,stroke:#4a148c
    classDef module3a fill:#fff3e0,stroke:#e65100
    classDef module3b fill:#e8f5e9,stroke:#1b5e20
    classDef module4 fill:#fce4ec,stroke:#880e4f
    classDef module5 fill:#fff9c4,stroke:#f57f17
    classDef module6 fill:#e0f2f1,stroke:#004d40

    class M1A,M1B,M1C,M1D module1
    class M2A,M2B,M2C,M2D module2
    class M3A,M3B,M3C module3a
    class M3D,M3E,M3F,M3G module3b
    class M4A,M4B,M4C,M4D,M4E,M4F module4
    class M5A,M5B,M5C,M5D module5
    class M6A,M6B,M6C module6
```

## Data Flow: Handbook Search

```mermaid
flowchart TD
    Start([User asks policy question])
    
    Start --> Handler[Handler receives message]
    Handler --> Agent[Agent started]
    Agent --> Model1[Model Step 1:<br/>Analyze question]
    Model1 --> Decision{Model decides<br/>to search?}
    
    Decision -->|Yes| ToolCall[Tool Step:<br/>search_handbook called]
    Decision -->|No| DirectAnswer[Model answers directly]
    
    ToolCall --> MCP[MCP Server receives request]
    MCP --> Validate[Validate input:<br/>1-500 chars]
    Validate --> Embed[Generate query embedding<br/>with Gemini]
    Embed --> Search[ChromaDB similarity search]
    Search --> Top5[Return top 5 passages<br/>with scores]
    
    Top5 --> ToolResult[Tool result to agent]
    ToolResult --> Model2[Model Step 2:<br/>Answer with citations]
    Model2 --> Extract[Extract cited rule IDs]
    Extract --> Filter[Filter sources to cited rules]
    Filter --> Confidence{Best score<br/>>= 0.7?}
    
    Confidence -->|Yes| Verified[confidence: verified]
    Confidence -->|No| Partial{Best score<br/>>= 0.5?}
    Partial -->|Yes| PartialConf[confidence: partial]
    Partial -->|No| LowConf[confidence: low]
    
    DirectAnswer --> Response
    Verified --> Response
    PartialConf --> Response
    LowConf --> Response
    
    Response([Return to user with<br/>reply + sources + confidence])

    classDef processNode fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef decisionNode fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef resultNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    
    class Handler,Agent,Model1,ToolCall,MCP,Validate,Embed,Search,Top5,ToolResult,Model2,Extract,Filter,DirectAnswer processNode
    class Decision,Confidence,Partial decisionNode
    class Verified,PartialConf,LowConf,Response resultNode
```

## Data Flow: Expense Claim Decision

```mermaid
flowchart TD
    Start([Receipt uploaded])
    
    Start --> Read[Receipt Reader extracts:<br/>vendor, date, amount]
    Read --> Confirm[User confirms/corrects]
    Confirm --> Enrich[Enrich with employee data:<br/>grade, department]
    
    Enrich --> Categorize[Categorize expense:<br/>meal/travel/hotel]
    Categorize --> LookupRules[Lookup rules from<br/>rule_card.csv]
    
    LookupRules --> CheckDate{Date in future<br/>or on weekend?}
    CheckDate -->|Yes, future| AutoReject1[Auto-reject:<br/>future date]
    CheckDate -->|Yes, weekend + not travel| AutoReject2[Auto-reject:<br/>weekend non-travel]
    CheckDate -->|Valid| CheckAmount
    
    CheckAmount{Amount vs<br/>policy limit?}
    CheckAmount -->|Over limit| ManagerReview1[Manager review:<br/>over limit]
    CheckAmount -->|Within limit| CheckReceipt
    
    CheckReceipt{Receipt<br/>required?}
    CheckReceipt -->|Required but missing| AutoReject3[Auto-reject:<br/>missing receipt]
    CheckReceipt -->|Has receipt or not required| CheckTravel
    
    CheckTravel{Travel mode<br/>allowed?}
    CheckTravel -->|Not allowed for grade| ManagerReview2[Manager review:<br/>travel mode]
    CheckTravel -->|Allowed| AutoApprove[Auto-approve]
    
    AutoReject1 --> Store
    AutoReject2 --> Store
    AutoReject3 --> Store
    ManagerReview1 --> RequestApproval[Request manager approval:<br/>Generate signed link]
    ManagerReview2 --> RequestApproval
    AutoApprove --> Store
    
    RequestApproval --> Store[Store claim in SQLite]
    Store --> Notify([Notify user of status])
    
    Notify --> WaitManager{Needs manager<br/>approval?}
    WaitManager -->|Yes| ManagerDecides[Manager clicks link]
    WaitManager -->|No| End([Done])
    
    ManagerDecides --> VerifyToken{Token valid<br/>and not expired?}
    VerifyToken -->|No| InvalidLink([Invalid link error])
    VerifyToken -->|Yes| VerifyOnce{Already<br/>decided?}
    VerifyOnce -->|Yes| AlreadyDecided([Already decided error])
    VerifyOnce -->|No| RecordDecision[Record approval/rejection]
    RecordDecision --> UpdateDB[Update claim status]
    UpdateDB --> End

    classDef extractNode fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef checkNode fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef approveNode fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef rejectNode fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef reviewNode fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    classDef storeNode fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    
    class Read,Confirm,Enrich,Categorize,LookupRules extractNode
    class CheckDate,CheckAmount,CheckReceipt,CheckTravel,VerifyToken,VerifyOnce,WaitManager checkNode
    class AutoApprove,RecordDecision,UpdateDB approveNode
    class AutoReject1,AutoReject2,AutoReject3 rejectNode
    class ManagerReview1,ManagerReview2,RequestApproval,ManagerDecides reviewNode
    class Store,Notify storeNode
```

## Component Interaction: MCP Server

```mermaid
graph TB
    subgraph "Main Process"
        Agent[Agent<br/>agent.py]
        Runtime[MCP Runtime<br/>mcp_runtime.py]
        ThreadPool[Thread Pool<br/>Executor]
    end
    
    subgraph "MCP Server Process"
        ServerMain[Server Main<br/>__main__.py]
        FastMCP[FastMCP Instance]
        SearchTool[search_handbook<br/>@mcp.tool]
        ClaimsTool[get_my_expense_claims<br/>@mcp.tool]
        Context[Request Context<br/>with asker_id]
    end
    
    subgraph "New Event Loop"
        EventLoop[asyncio<br/>Event Loop]
        StdioClient[stdio_client]
        Session[ClientSession]
    end
    
    Agent -->|async call| Runtime
    Runtime -->|submit to thread| ThreadPool
    ThreadPool -->|create| EventLoop
    EventLoop -->|run| StdioClient
    StdioClient -->|stdin/stdout| ServerMain
    ServerMain --> FastMCP
    
    StdioClient -->|initialize| Session
    Session -->|tool call| FastMCP
    FastMCP -->|route| SearchTool
    FastMCP -->|route| ClaimsTool
    
    Context -.->|injected| SearchTool
    Context -.->|injected| ClaimsTool
    
    SearchTool -->|result| Session
    ClaimsTool -->|result| Session
    Session -->|JSON| StdioClient
    StdioClient -->|return| EventLoop
    EventLoop -->|future.result()| ThreadPool
    ThreadPool -->|return| Agent
    
    Note1[Note: Server runs in separate<br/>process, started by stdio_client]
    Note2[Note: Each request gets new<br/>event loop in worker thread]
    Note3[Note: Context carries asker_id<br/>from _meta, invisible to model]
    
    classDef mainProcess fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef serverProcess fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef eventLoopProcess fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef noteStyle fill:#fff9c4,stroke:#f57f17,stroke-width:1px,stroke-dasharray: 5 5
    
    class Agent,Runtime,ThreadPool mainProcess
    class ServerMain,FastMCP,SearchTool,ClaimsTool,Context serverProcess
    class EventLoop,StdioClient,Session eventLoopProcess
    class Note1,Note2,Note3 noteStyle
```

## Security Architecture

```mermaid
graph TB
    subgraph "Public Interface"
        WebUI[Web UI]
        CLIUI[CLI]
    end
    
    subgraph "API Gateway"
        FastAPI[FastAPI<br/>Public Endpoints]
        CORS[CORS Config]
    end
    
    subgraph "Authentication Layer"
        EmployeeID[Employee ID<br/>from dropdown]
        CSV[employees.csv<br/>validation]
    end
    
    subgraph "Authorization Layer"
        ContextInjection[Context Injection]
        ToolIsolation[Tool Isolation:<br/>No employee_id in input]
        MetaData[_meta.asker_id]
    end
    
    subgraph "Secret Management"
        EnvFile[.env file<br/>not in git]
        APIKeys[API Keys:<br/>Gemini, LangSmith]
        ApprovalKey[approval.key<br/>HMAC signing]
    end
    
    subgraph "Input Validation"
        Pydantic[Pydantic Models]
        ImageValidation[Image Type Check]
        TokenValidation[Approval Token<br/>Signature Check]
    end
    
    subgraph "SQL Safety"
        Parameterized[Parameterized<br/>Queries]
        SQLite[SQLite DB]
    end
    
    subgraph "Token Security"
        HMAC[HMAC-SHA256]
        Expiry[48-hour expiry]
        OneTime[One-time use]
        SignatureCheck[Signature<br/>verification]
    end
    
    WebUI --> FastAPI
    CLIUI --> FastAPI
    FastAPI --> CORS
    CORS --> EmployeeID
    EmployeeID --> CSV
    CSV --> ContextInjection
    ContextInjection --> MetaData
    MetaData --> ToolIsolation
    
    FastAPI --> Pydantic
    Pydantic --> ImageValidation
    Pydantic --> TokenValidation
    
    TokenValidation --> SignatureCheck
    SignatureCheck --> HMAC
    SignatureCheck --> Expiry
    SignatureCheck --> OneTime
    
    HMAC --> ApprovalKey
    ApprovalKey --> EnvFile
    APIKeys --> EnvFile
    
    ToolIsolation --> Parameterized
    Parameterized --> SQLite
    
    classDef publicLayer fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef authLayer fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef secretLayer fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px
    classDef validationLayer fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef sqlLayer fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef tokenLayer fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    
    class WebUI,CLIUI publicLayer
    class EmployeeID,CSV,ContextInjection,ToolIsolation,MetaData authLayer
    class EnvFile,APIKeys,ApprovalKey secretLayer
    class Pydantic,ImageValidation,TokenValidation validationLayer
    class Parameterized,SQLite sqlLayer
    class HMAC,Expiry,OneTime,SignatureCheck tokenLayer
```

---

## How to Use These Diagrams

### In Markdown Viewers
Most modern markdown viewers (GitHub, GitLab, VS Code, etc.) support Mermaid diagrams natively. Simply view this file and the diagrams will render automatically.

### In Documentation Sites
If you're using documentation generators like MkDocs, Docusaurus, or VitePress, they typically have Mermaid plugins available.

### Export to Images
You can use tools like:
- **Mermaid Live Editor**: https://mermaid.live
- **VS Code Extensions**: Mermaid Preview
- **CLI Tools**: `mmdc` (mermaid-cli)

### In Presentations
Export the diagrams to PNG/SVG and include them in slides, or use tools like Marp that support Mermaid directly.

---

**Last Updated**: 2025
**FinnacleDesk Version**: 1.0.0
