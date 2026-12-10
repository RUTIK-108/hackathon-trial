# CodeSense Architecture

```mermaid
flowchart TD
    subgraph CLIENT["Clients"]
        UI["Streamlit UI<br/>login, ingest, chat, analyze, tests"]
        EVAL["Eval script<br/>eval/run_eval.py"]
    end

    subgraph API["FastAPI service"]
        AUTH["JWT auth<br/>bcrypt + python-jose"]
        R1["POST /api/repository/ingest"]
        R2["GET /api/repository/.../status"]
        R3["POST /api/chat"]
        R4["POST /api/analyze"]
        R5["POST /api/generate-tests"]
    end

    subgraph INGEST["Ingestion pipeline (background task)"]
        FETCH["Fetch<br/>git clone --depth 1 or safe ZIP extract"]
        WALK["Walk and classify<br/>skip .git, venv, build, migrations"]
        PCODE["Code parser<br/>Python ast: functions, classes, imports, calls"]
        PDJ["Django parser<br/>URL to view to form to template"]
        PDOC["Docs and config parser<br/>md, rst, yaml, json, toml"]
        PLOG["Log and test parser<br/>tracebacks, JUnit XML"]
        PIMG["Vision model<br/>screenshot to text + UI element JSON"]
        CHUNK["Chunks<br/>path, lines, kind, modality, text"]
        LINK["Cross-modal linker<br/>UI element to view or template"]
        EMB["Embedder<br/>all-MiniLM-L6-v2"]
    end

    subgraph STORES["Embedded stores (one set per repo_id)"]
        FILES[("Workspace files<br/>cloned repo, images")]
        CHROMA[("ChromaDB<br/>vectors + metadata")]
        BM25[("BM25 index<br/>rank_bm25")]
        CGRAPH[("Code graph<br/>NetworkX")]
        SQL[("SQLite<br/>users, status, results")]
    end

    subgraph AGENT["LangGraph agent"]
        ROUTER["Router<br/>picks mode and allowed tools"]
        INV["Investigator LLM<br/>Qwen 27B via Groq"]
        TOOLS["ToolNode<br/>search, graph, read, image, scan"]
        VISION["Vision check<br/>original image + retrieved code"]
        SCAN["Static scan<br/>bandit, ruff (read-only)"]
        VER["Verifier<br/>citations resolve, line ranges valid"]
        ANSWER["Final answer<br/>with verified citations"]
    end

    %% Clients to API
    UI --> AUTH
    EVAL --> R3
    AUTH --> R1
    AUTH --> R2
    AUTH --> R3
    AUTH --> R4
    AUTH --> R5

    %% Ingestion flow
    R1 --> FETCH
    FETCH --> WALK
    WALK --> PCODE
    WALK --> PDJ
    WALK --> PDOC
    WALK --> PLOG
    WALK --> PIMG
    PCODE --> CHUNK
    PDJ --> CHUNK
    PDOC --> CHUNK
    PLOG --> CHUNK
    PIMG --> CHUNK
    CHUNK --> LINK
    LINK --> EMB

    %% Writes to stores
    FETCH --> FILES
    EMB --> CHROMA
    CHUNK --> BM25
    PCODE --> CGRAPH
    PDJ --> CGRAPH
    INGEST -->|"status updates"| SQL
    R2 --> SQL

    %% Agent flow
    R3 --> ROUTER
    R4 --> ROUTER
    R5 --> ROUTER
    ROUTER --> INV
    INV -->|"tool calls"| TOOLS
    TOOLS -->|"results"| INV
    TOOLS --> CHROMA
    TOOLS --> BM25
    TOOLS --> CGRAPH
    TOOLS --> FILES
    TOOLS --> SCAN
    INV --> VISION
    VISION --> INV
    INV --> VER
    VER -->|"repair retry"| INV
    VER --> ANSWER
    ANSWER --> SQL
    ANSWER --> UI
```
