Survey GPT - Enterprise Election Analytics Platform

## 1. System Overview
Survey GPT is an advanced, deterministic AI analytics platform designed for interrogating Andhra Pradesh (AP) Election Survey data. It operates as a state machine rather than a standard chatbot. The system enforces strict security guardrails, prevents LLM hallucinations through decoupled execution, and generates proactive demographic insights alongside dynamic UI chart configurations.

## 2. Strict Architectural Directives (AGENT RULES)
As the AI coding agent building this system, you MUST adhere to the following principles:
* **No Monolithic Prompts:** Logic must be distributed across discrete LangGraph nodes. Do not attempt to handle routing, SQL generation, and charting in a single LLM call.
* **Decoupled Execution:** The LLM is a reasoning engine only. It must NEVER perform mathematical aggregations, sum calculations, or averages. All math must be pushed to PostgreSQL.
* **Model Context Protocol (MCP):x** All database interactions must be isolated behind an MCP server exposing strict, Pydantic-typed tools.
* **Fail-Safe Routing:** Every query must pass through a domain classifier before reaching the SQL agent.

## 3. Technology Stack
* **Orchestrator:** LangGraph (Python)
* **Tool Layer:** Model Context Protocol (MCP) Python SDK
* **LLM:** Claude Sonnet 4.5/ Claude Opus 4.6 (Optimized for tool calling)
* **Database:** PostgreSQL (Read-Only access, heavily utilizing Semantic Views and CUBE/CROSSTAB functions)

## 4. LangGraph State Machine Definition
The system relies on a global `SurveyGPTState` (TypedDict) passed between nodes.

### Required State Variables:
* `messages`: List of chat messages/history.
* `is_ap_domain`: Boolean (True if query is related to AP elections).
* `query_type`: String ("GENERIC" or "SPECIFIC").
* `entities`: Dictionary mapping user jargon to database columns (e.g., `{"party": "tdp"}`).
* `sql_query`: String (The generated SQL statement).
* `db_results`: List of dictionaries (The raw output from the database).
* `error_count`: Integer (Tracks SQL syntax failures, max 3).
* `chart_config`: Dictionary (The JSON payload for the frontend UI).

## 5. Node Architecture & Responsibilities

### Phase 1: Security & Routing
* **`Domain_Classifier` Node:** A LLM call to verify the query is about AP Elections. If not, route to END.
* **`Entity_Mapper` Node:** Uses a hardcoded Business Glossary to map slang (e.g., "Tara Data") to correct DB columns (e.g., "tdp"). Sets `query_type` to GENERIC or SPECIFIC.

### Phase 2: Execution & Self-Healing
* **`Macro_Analyst` Node:** For generic queries. Bypasses the LLM SQL generator and fetches predefined dashboard views.
* **`SQL_Agent` Node:** Uses injected schema and mapped entities to write precise PostgreSQL.
* **`DB_Executor` Node:** Executes the SQL via MCP. 
  * *Conditional Edge:* If execution throws a Postgres syntax error, increment `error_count` and route back to `SQL_Agent`. Fail gracefully after 3 retries.

### Phase 3: Proactive Analytics & Synthesis
* **`Proactive_Analyst` Node:** Runs in parallel or immediately after data fetch. Executes a multi-dimensional OLAP `CUBE` query to find hidden anomalies in Age, Caste, and Gender data.
* **`Chart_Configurator` Node:** Enforces a Pydantic schema to map SQL output to a standardized frontend JSON configuration (supporting bar, line, pie, map).
* **`Final_Responder` Node:** Synthesizes the primary answer, proactive insights, and chart JSON into the final output payload.

## 6. MCP Tool Specifications
The MCP server must expose the following tools to the LangGraph orchestration layer:
1. `get_table_schema()`: Returns DDL for permitted election views.
2. `execute_read_only_sql(query: str)`: Executes SQL. Must enforce SELECT-only operations.
3. `fetch_demographic_cube(region: str)`: Executes a pre-defined complex PostgreSQL CUBE query for demographic analysis.