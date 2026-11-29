# WeatherStream Engineering Rules & Governance

> **CRITICAL DIRECTIVE**: This document governs all development activities for the WeatherStream project. It MUST be read and strictly followed by all engineering agents and developers before initiating any development session or action.

---

## 1. Core Operating Principles

1. **User Control Above All**: The user retains full control and oversight over all architectural decisions, external connections, credentials, and software installations.
2. **Explicit Human Authorization**: Never assume implicit approval. Major implementation steps, external API registrations, Docker operations, database connections, Kafka setups, and repository synchronization require explicit user approval.
3. **Zero-Cost Preference**: All data sources, infrastructure tools, and libraries must operate within genuinely free tiers. If any requirement introduces a potential cost, STOP, explain the trade-offs, and recommend free alternatives.
4. **Synchronous Documentation**: Documentation is written and maintained concurrently with development, never deferred to project completion.

---

## 2. Section A: External Access & Connections Protocol

If the project requires anything outside the local development environment, you **MUST ask the user before proceeding**.

### Prohibited Autonomous Actions
You must **NEVER** independently:
- Register an account or generate credentials.
- Obtain or scrape API keys or tokens.
- Enable external integrations or cloud services.
- Connect to an external service using the user's identity.
- Create cloud resources (AWS, GCP, Azure, Databricks).
- Enable billing or submit credit card information.
- Install or configure external software or containers without explicit prior approval.
- Ask the user to paste passwords, API keys, or private tokens into the chat.

### The 9-Step User Approval Process
Whenever an external connection or service is proposed, present the following structured briefing and wait for confirmation:
1. **Required Access**: Explain exactly what access or connection is needed.
2. **Technical Rationale**: Explain why the project needs it.
3. **Official References**: Provide the official website and documentation URL.
4. **Cost & Limits**: Verify whether it is 100% free and identify quota/rate limits.
5. **Billing Requirement**: Clarify whether a credit card or billing account is required (prefer services requiring neither).
6. **Self-Service Guide**: Provide clear, step-by-step instructions for the user to obtain or configure it themselves.
7. **Secure Storage**: Tell the user where to store the credentials locally (e.g., in `.env` ignored by git).
8. **User Confirmation Gate**: Explicitly pause and wait for the user's confirmation that it is ready.
9. **Execution**: Only then proceed with code or configuration relying on that service.

---

## 3. Section B: Mandatory Project Documentation

The following twelve documentation files must exist and be maintained across all project phases:

1. `rules.md`: This file. Operating principles, approval gates, and workflow standards.
2. `architecture.md`: Authoritative description of the current system design, data flows, Medallion Lakehouse layers, and components.
3. `README.md`: Project summary, setup guide, prerequisites, repository details, and developer guide.
4. `CHANGELOG.md`: Chronological changelog following Keep a Changelog standards.
5. `docs/implementation-log.md`: Detailed engineering log explaining WHAT changed, WHY it changed, and HOW the code implements decisions.
6. `docs/data-sources.md`: Comprehensive registry of data sources (OpenAQ, Open-Meteo, etc.), endpoints, schemas, update frequencies, and limitations.
7. `docs/data-dictionary.md`: Schema dictionary defining entities, field names, data types, nullability, and business definitions across Bronze, Silver, and Gold layers.
8. `docs/data-quality.md`: Quality thresholds, schema validations, null checks, outlier detection rules, and remediation policies.
9. `docs/runbook.md`: Operational manual detailing startup commands, health checks, pipeline triggers, and incident troubleshooting.
10. `docs/testing.md`: Verification protocols, unit/integration testing strategies, contract tests, and execution commands.
11. `docs/cost-and-limitations.md`: Audit of all free-tier quotas, rate limits, infrastructure memory/CPU footprints, and cost avoidance mechanisms.
12. `docs/decisions/`: Architecture Decision Records (ADRs) with sequential numbering (e.g., `0001-source-selection.md`).

---

## 4. Section C: Architecture Documentation Standards

`architecture.md` must remain the single source of truth for the system architecture, containing:
- Business problem and objectives.
- Medallion Architecture (Bronze landing, Silver curated, Gold dimensional/analytical).
- Component breakdowns: Ingestion Engine, Kafka Streaming Broker, PostgreSQL Metadata & Storage, Local/Cloud Lakehouse Landing, Databricks Delta Lake connectivity, Data Quality & Validation engine, Orchestration & Scheduling.
- Architecture diagrams (Mermaid flowcharts & sequence diagrams).
- Historical vs. incremental ingestion strategies.
- Error handling, dead-letter queues (DLQ), retry logic, and recovery.
- Security and credential management.
- Free-tier cost boundaries.

For every significant architectural choice, evaluate:
1. What decision was made?
2. Why was it necessary?
3. What alternatives were considered?
4. Why was this approach selected?
5. What are its advantages and disadvantages?
6. What files, modules, schemas, or workflows are affected?
7. How does the implementation reflect this decision?
8. What future limitations or consequences should we understand?

---

## 5. Section D: Architecture Decision Records (ADRs)

Document every meaningful architectural decision under `docs/decisions/` using sequential naming:
- Format: `docs/decisions/NNNN-title-in-kebab-case.md` (e.g., `0001-source-selection.md`).
- Minimum sections: Title, Status, Context, Decision, Alternatives Considered, Consequences (Positive/Negative), Implementation Details.

---

## 6. Section E: Change Documentation Protocol

Whenever code or configuration is modified:
1. Update `CHANGELOG.md` with:
   - Date.
   - Change description.
   - Reason for change.
   - Files created, modified, or removed.
   - Important implementation details.
   - Impact on runtime behavior or architecture.
   - Tests executed and actual results.
   - Any user action required.
2. Update `docs/implementation-log.md` with an in-depth chronological breakdown of the engineering work.

---

## 7. Section F: Pre-Implementation & Post-Implementation Workflow

### Pre-Implementation (Gate)
Before every major implementation step, provide:
- **What**: Exactly what is going to be done.
- **Why**: Why it is needed.
- **Component**: Architectural component affected.
- **Files**: Exact files to be created or modified.
- **Outcome**: Expected outcome and test criteria.
- **Action**: **PAUSE AND WAIT FOR USER APPROVAL.**

### Post-Implementation (Verification)
After approval and execution:
- Summarize what changed.
- Identify key code sections.
- Explain design alignment.
- Provide exact test commands.
- Report actual test outputs.
- Update relevant documentation.

---

## 8. Section G: End-of-Session Handoff Protocol

At the end of every work session or when pausing, provide:
1. Current project phase.
2. Completed work.
3. Files created or modified.
4. Architecture decisions recorded.
5. Documentation updated.
6. Tests performed and actual results.
7. External connections or user actions pending.
8. The next proposed step.

---

## 9. Repository Reference
- GitHub Repository: [WeatherStream](https://github.com/ChanakyaSreeHarshaG/WeatherStream/tree/main)
- Local Path: `d:\Projects\WeatherStream`
