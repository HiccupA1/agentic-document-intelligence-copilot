# Build Plan

## Phase 0: Scaffold and Mock Agent - Complete

Created the local full-stack scaffold, deterministic agent workflow, mock tools, trace output, and sample data.

## Phase 1: Acceptance Criteria Drafting - Complete

Implemented structured acceptance criteria drafting for `draft_acceptance_criteria`.

Current capabilities:

- Rewrites raw feature descriptions into user story format
- Generates Given/When/Then acceptance criteria
- Adds edge cases, non-functional requirements, assumptions, and clarification questions
- Scores Definition of Ready readiness
- Shows agent trace steps for planning, mock tool calls, evaluation, output, and human review
- Records lightweight audit summaries locally

## Phase 2: Epic Decomposition and DoR Checks - Complete

Implemented structured epic decomposition and Definition of Ready analysis.

Current capabilities:

- Decomposes vague epics and feature ideas into 4 to 6 user stories
- Adds persona, goal, business value, acceptance criteria preview, priority, complexity, dependencies, and risks
- Runs INVEST checks for each generated story
- Creates release slices for MVP, later enhancement, and operational/admin work
- Scores Definition of Ready across persona, goal, value, criteria, dependencies, edge cases, non-functional needs, testability, scope, and ambiguity
- Returns passed checks, failed checks, recommendations, risk flags, and human review reasons

## Phase 3: Backlog Scoring and Prioritization - Complete

Implemented deterministic backlog scoring and prioritization.

Current capabilities:

- Parses pasted backlog lists, vague product goals, or mock Jira fallback data
- Scores reach, impact, confidence, effort, risk reduction, and readiness
- Ranks backlog items with high, medium, and low priority labels
- Identifies quick wins, high-risk items, blocked items, and sprint candidates
- Records prioritization-specific audit metadata
- Renders prioritization results in the frontend

## Phase 4: MCP-Style Integration Layer - Complete

Implemented a registry-based MCP-style mock tool layer.

Current capabilities:

- Defines a common MCP-style base tool interface with manifests and `execute`
- Registers Jira, SharePoint, Teams, and audit mock tools
- Exposes `GET /tools` and `POST /tools/run`
- Refactors agent workflows to call tools through `ToolRegistry`
- Adds tool trace metadata for tool name, input summary, output summary, and status
- Adds a frontend Tool Explorer for manifests and simple tool execution

## Phase 5: Real LLM / Claude Agent SDK Adapter - Implemented

Added a safe LLM adapter layer while preserving deterministic mock behavior.

Current capabilities:

- Supports mock mode by default
- Supports optional LLM-assisted mode
- Adds OpenAI-compatible provider shell using environment variables
- Adds `/llm/status`
- Adds runtime metadata to agent responses
- Adds JSON guard validation and fallback behavior
- Adds prompt templates for all agent tasks
- Adds frontend runtime selector and status panel

## Phase 6: Real Integration, RAG Grounding, and Evaluation - Implemented

Current capabilities:

- Adds real GitHub REST API tools for issue search, issue retrieval, and issue creation
- Keeps mock Jira, SharePoint, Teams, and audit tools intact
- Connects GitHub issue search to prioritization as bounded optional context
- Adds local markdown/text RAG ingestion, retrieval, and citation metadata
- Marks unsupported source-dependent claims instead of fabricating citations
- Adds an evaluation harness with a PO benchmark dataset
- Calculates task success, JSON validity, tool success, fallback rate, latency, groundedness, and citation coverage
- Adds benchmark measurement fields for manual time, agent time, manual corrections, and agent corrections
- Adds `GET /metrics` and `POST /benchmark`
- Adds a frontend Evaluation & Metrics panel

Limitations:

- GitHub issue creation requires a configured `GITHUB_TOKEN`
- Public unauthenticated GitHub requests are subject to lower rate limits
- RAG uses a deterministic local fallback by default rather than a full vector database
- Efficiency improvements are not claimed until real benchmark measurements are submitted
