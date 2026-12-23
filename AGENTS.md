# Repository Agent Instructions

<!-- codebase-memory-mcp:start -->
# Codebase Memory

## Codebase Knowledge Graph (codebase-memory-mcp)

This project uses codebase-memory-mcp to maintain a knowledge graph of the codebase.
ALWAYS prefer MCP graph tools over grep/glob/file-search for code discovery.

### Priority Order
1. `search_graph` — find functions, classes, routes, variables by pattern
2. `trace_path` — trace who calls a function or what it calls
3. `get_code_snippet` — read specific function/class source code
4. `check_index_coverage` — validate candidate paths and missed ranges before claims
5. `query_graph` — run Cypher queries for complex patterns
6. `get_architecture` — high-level project summary

### Evidence tiers
- **Scout (Tier 1):** quick positive lookup with few calls and targeted source checks. Mark it provisional; do not make negative or exhaustive claims.
- **Verify (Tier 2, default):** task-directed graph evidence, relevant trace directions, exact snippets for material claims, and relevant pagination.
- **Auditor (Tier 3):** bounded-scope full verification with current generation, complete relevant pagination, both call directions and broader relationships when material, and every limitation disclosed.
- After candidate paths are known in any tier, call `check_index_coverage` once with every evidence path. Add relevant scopes for negative or exhaustive claims. A clean result means no recorded gap, not proof of completeness. For partial, skipped, excluded, stale, pending, or unknown coverage, read/grep the reported ranges or scope before relying on graph results.

### When to fall back to grep/glob
- Searching for string literals, error messages, config values
- Searching non-code files (Dockerfiles, shell scripts, configs)
- When MCP tools return insufficient results

### Examples
- Find a handler: `search_graph(name_pattern=".*OrderHandler.*")`
- Who calls it: `trace_path(function_name="OrderHandler", direction="inbound")`
- Read source: `get_code_snippet(qualified_name="pkg/orders.OrderHandler")`

### Session resets and subagents
- At session start or after compaction, confirm the nearest graph project and generation with `list_projects` or `index_status`, then choose Scout, Verify, or Auditor.
- Before spawning a subagent, query the graph and coverage in the parent. Pass the tier, project, generation/freshness, bounded scope, queries and pagination state, qualified symbols, paths, call-chain findings, coverage evidence with ranges/reasons, source fallback already performed, and unresolved questions in the delegated task context.
- Do not assume subagents inherit MCP access or the parent conversation. If a child lacks MCP tools, it must not call or claim MCP access. It should use the supplied evidence and read/grep exact source, especially every reported missed-coverage range.
<!-- codebase-memory-mcp:end -->

## Automatic skill selection

Select and apply the relevant skills automatically for the authorized task. The user does not need to name them or approve their use each time. Read each selected skill's `SKILL.md` using the current session's skill catalog; do not hard-code machine-specific installation paths here. Briefly announce the skill on first use in a conversation.

| Skill | Apply when | Expected result |
| --- | --- | --- |
| `codebase-memory` | Discovering code, tracing callers or dependencies, understanding architecture, or assessing change impact. | Graph evidence with coverage checks according to the rules above. |
| `mattpocock-skills:diagnosing-bugs` | Fixing a reported bug, error, failing behavior, or performance regression. | A reproducible signal, an identified cause, a focused fix, and verification of the original symptom; add a regression test where a suitable test seam exists. |
| `mattpocock-skills:codebase-design` | Designing or restructuring modules, changing their interfaces, or improving testability. | A justified module/interface design that fits the existing codebase and keeps changes within the task. |
| `mattpocock-skills:code-review` | The user requests a review, or code changes are ready for a PR. | Review of the actual diff against both repository standards and the originating requirements, following the skill's separate review axes. |
| `mattpocock-skills:pr` | Writing or updating a PR description, including when creating a PR. | A concise description of the final change, concrete verification evidence, and relevant merge risks using the skill's template. |

Apply skills according to their triggers; do not run all five for every task. Routine edits do not require architectural redesign. Documentation-only changes need proportionate validation rather than the full application test suite.

If a selected skill or required tool is unavailable, disclose the limitation and perform the parts supported by the available tools. If graph tools are unavailable, use focused source reads/searches and state that graph coverage could not be checked; do not claim graph verification. Ask for missing information only when it blocks the task and cannot be established from the repository, connected tools, or conversation.

## Change, review, and PR workflow

1. **Establish scope.** Read applicable nested `AGENTS.md` files and relevant repository guidance. Use the user request, linked issue, or available spec as the requirements. Consult `GLOSSARY.md` and relevant ADRs when present. Inspect the working tree and preserve unrelated user changes.
2. **Understand and implement.** Use Codebase Memory for structural discovery. Apply diagnosis or design skills when their triggers match, then make focused changes that fulfill the requirements without unrelated refactoring.
3. **Verify behavior.** Discover the repository's actual check commands from its documentation, manifests, and CI configuration. Run relevant tests and applicable lint, type, and build checks. For bug fixes, verify the original reproduction and a meaningful regression test when feasible. Do not invent passing results or add tests that merely mirror the implementation.
4. **Review before a PR.** Apply `mattpocock-skills:code-review` to code changes before creating or updating their PR. Use the PR target branch as the fixed point; for a standalone review, use the user-specified reference or derive the intended base from repository/remote metadata. Ask only if the base remains ambiguous. Include relevant untracked files and the originating requirements. Follow the skill's isolated review agents when supported, passing the graph evidence required above. Fix material findings within the authorized implementation scope and rerun checks affected by those fixes. For review-only requests, report findings without editing code unless fixes are also requested.
5. **Prepare and create the PR.** When the task authorizes a PR, use Git/GitHub tools for the branch, commits, push, and PR creation or update. Apply `mattpocock-skills:pr` to the description, respect any repository PR template, and describe the final implementation with actual verification results. The `pr` skill formats the description; it does not itself create the PR or run CI.
6. **Check the PR.** Inspect available CI checks and review feedback. Address failures and requested changes within the task scope, then rerun relevant checks and update the PR. Report pending checks and external blockers accurately. Merge or deploy only when the user has authorized that action.
7. **Report the result.** Summarize what changed, which checks ran and their outcomes, any remaining limitations, and the PR link when one was created. Distinguish checks that passed from those that failed, were skipped, or remain pending.
