---
name: feature-development
description: >
  Vertical slicing, short-lived branches, and tests-travel-with-code. Use when
  adding product features incrementally.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.feature-development
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: []
  checklists: [checklists/feature-development-checklist.md]

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: []
  optional_tools: []
---
# Feature-Development skill

End-to-end delivery of a single feature through the V-model: from requirement
slice to merged, traced, tested increment -- without breaking the architecture
or the release.

## 1. Purpose and scope

**Purpose.** Give engineers a repeatable feature workflow that keeps scope
small, traceability intact, and merges safe on safety-relevant codebases.

**In scope.** Feature scoping and slicing, branch-per-feature workflow, design
notes and ADRs for feature decisions, implementation per `implementation`,
test pyramid per feature (unit -> integration -> system), feature flags and
conditional compilation, and merge readiness.

**Non-goals.** Portfolio planning and release trains (see `release`). Starts at
an approved requirement slice, ends at a merged, traced feature.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | ISO/IEC/IEEE 12207 Life cycle processes | 2017 | Software implementation and integration processes | `https://www.iso.org/standard/63712.html` |
| 2 | ISO 26262-6 Software level | 2018 | Clauses 5-9: design, construction, verification per ASIL | `https://www.iso.org/standard/68388.html` |

## 3. Feature workflow rules

1. **Slice vertically.** Each feature delivers a thin end-to-end increment
   (requirement -> code -> test) in one merge; horizontal layers ("all drivers,
   no tests") are not mergeable units.
2. **Branch per feature, short-lived.** Branches live days, not months; rebase
   on `main` regularly. Stale branches accumulate silent conflicts -- the
   oldest open feature branch is a project metric reviewed weekly.
3. **Flags, not forks.** Incomplete features hide behind compile-time or
   runtime flags with a removal date; commented-out code and parallel
   implementations are defects.
4. **Tests travel with code.** The feature merge includes its unit,
   integration, and requirement-trace updates; "tests in a follow-up" is a
   blocking finding.
5. **Safety-relevant features** follow the integrity level's independence and
   review rules (`safety` S6) from the first commit, not retrofitted at merge.

## 4. Merge gates (blocking)

1. Requirement slice traced through code to tests in the matrix.
2. Static analysis clean; coverage target met for new code.
3. Reviews complete with dispositions; independence satisfied per ASIL/SIL/DAL.
4. No dead flags, no commented-out code, no TODO-without-issue.

Every gate reports one verdict from a fixed vocabulary:

| Verdict | Meaning |
|---|---|
| PASS | Evidence exists and covers the gate; cite the artifact path |
| FAIL | Evidence exists and shows the gate is not met |
| NOT RUN | No attempt was made |
| BLOCKED | An external condition prevents the attempt; state the reason |
| INCOMPLETE | Partial evidence; state exactly what is missing |

Unknown or missing evidence is never reported as PASS.

## 5. Verification of this skill (Phase 4 gate)

- Standards carry number + version + clause + URL (S2).

## 6. Planning modes, phase boundaries and stage routing

### Planning modes

Choose the planning mode before producing a plan. State the choice with one brief reason and let the human override it.

**Inline plan (default).** For bounded, well-understood work: ordinary features, bug fixes, refactors, configuration changes, and multi-file edits. The plan is the conversation: concise, file-and-symbol specific, with no persisted artifacts. Keep it proportional to the risk.

**Persisted plan.** For substantial work when at least one signal exists:

- Requirements or boundaries need discovery before planning.
- The work changes architecture, public contracts, data models, or cross-system behavior.
- Several dependent subsystems need decomposition and dependency tracking.
- The plan must survive the session for handoff, audit, or coordination.
- The work adds state, handlers, or responsibility to an already oversized module.

| Signal | Mode |
|---|---|
| Bounded change, one subsystem, design already understood | Inline |
| Requirements or boundaries still need discovery | Persisted |
| Public contract, data model, or cross-system behavior changes | Persisted |
| Several dependent subsystems with ordering constraints | Persisted |
| The plan must survive the session for handoff or audit | Persisted |
| A stateful change inside an already oversized module | Persisted |

File count and estimated duration alone do not make work substantial. When in doubt, use an inline plan.

**One rule:** when an implementation choice exists, do not write code until the human has approved a written plan. A typo or exact mechanical replacement with no choice to review may skip planning.

### Phase boundaries and backflow

**Phase boundaries are hard.** Discovery stops after the design record; planning stops after the approved task plan; implementation stops after the plan is executed and verified. Each next phase starts with a separate human request. Do not chain phases in one invocation even when the original request names several.

**Expect backflows:** discovery may loop on new requirements; planning may return to discovery when it finds a design flaw; implementation may return to planning for a material change or to discovery when the design is wrong; verification may return to implementation for bugs.

| From | Back to | Trigger | What carries over |
|---|---|---|---|
| Planning | Discovery | A design flaw or a missing requirement | The finding that invalidates the design |
| Implementation | Planning | A material scope, contract, or task-order change | The new constraint and the affected tasks |
| Implementation | Discovery | The design itself cannot work | The evidence that the design is wrong |
| Verification | Implementation | A bug or a failing acceptance criterion | The failing test and its output |

After two loops on the same issue, stop and ask whether to reconsider the approach instead of looping a third time. Escalation means: restate the issue, show both attempts, name the assumption that failed, and offer to return to approach selection.

### Stage routing

This skill owns delivery; stage specialists own their decisions. Route before loading specialists.

Load-first order:

1. Shared contract: repository instructions and the working agreement.
2. Durable plan state: the persisted plan or task artifact, if one exists.
3. Project profile: target, toolchain, versions, and constraints from the project configuration.
4. Intake: the requirement slice, its acceptance criteria, and the unknown values.
5. Toolchain: build, test, and analysis commands with exact versions.
6. Specialists: the skills that own each stage.

Trigger precedence:

- On a combined request (feature plus safety plus release), this skill takes the first route and keeps the plan; load it before overlapping specialists.
- For a single stage with a settled plan, load the narrowest specialist directly instead of this skill.
- Never load two diagnostics skills for one symptom: pick the log, bus, or fault owner first, then escalate.

Intake gate: never invent a pin, voltage, current, memory size, library version, target revision, or upload command. Ask for the value, or proceed with a labeled assumption plus the verification step that would confirm it. Record unknown values in the plan.

| Need | Owning skill | Evidence focus |
|---|---|---|
| Requirement slice, traceability matrix | requirements, requirements-traceability | requirement-to-test link |
| Architecture, interfaces, impact | architecture, software-architecture, change-impact | design record and contract |
| Implementation conventions | implementation | build and focused tests |
| Unit and integration tests | unit-test, integration-test | test output |
| System and HIL validation | system-test, validation | system-level evidence |
| Safety analysis and integrity | safety | hazard and integrity evidence |
| Review and static analysis | code-review, static-analysis | findings and dispositions |
| Commit and release | git, release | reviewed change set |

Not this skill:

- Not release planning or a portfolio of features: the release workflow owns trains and cut criteria.
- Not the safety case: safety analysis owns hazards and integrity claims; this skill only keeps the feature traceable to them.
- Not a review: code-review owns findings and dispositions.
- Not proof of behavior on a target: validation and system test own that evidence.

Combined-workflow recipes, in default order:

- General combined request: route -> discovery and design -> planning -> implementation -> verification -> review -> commit.
- Safety-relevant feature: requirement slice -> safety impact -> design -> plan -> implement -> independent review -> validation evidence.
- Feature on an unfamiliar codebase: codebase analysis -> discovery -> design -> plan -> implement.
- Feature plus release: finish the feature first; release readiness is a separate gate after the completion summary.

## 7. Discovery and design

1. **Orient silently.** Read the project guidance, existing design records, and recent work. Determine whether this is new work, an extension, or greenfield.
2. **Interview one question at a time.** Prefer 2-4 concrete options over open prompts. Skip questions already answered by context; confirm instead. Push back on scope: first-version need, ship-without-it, real versus hypothetical use case.
3. **Decompose before detailing.** If the request names several independent subsystems, say so and split it. Each substantial part gets its own design record and plan.
4. **Research the codebase.** Read implementations, edge cases, error handling, and data flows - not just signatures. When research spans many areas, delegate read-only research and assemble cited findings. Record a table: concern, existing solution, decision (reuse, modify, delete, or new), and the current requirement that drives it. A new concept must map to a present requirement, not a hypothetical consumer.
5. **Explore 2-3 approaches.** The first approach keeps the existing architecture with the smallest correct change. For each: sketch, pros, cons, complexity. Recommend one and explain why. Get explicit approval before detailing the design.
6. **Present the design in batches and get approval per batch:** user stories and acceptance criteria; architecture and domain model; API and data model; trade-offs and open questions. Never skip a batch silently - say it does not apply. If two loops on one batch fail, offer to return to approach selection.
7. **Self-review before handoff:** placeholder scan (no TBD/TODO), internal consistency, single-plan scope, ambiguity resolved explicitly, and necessity (delete concepts justified only by completeness, consistency, or hypothetical reuse).

The design record covers problem, scope, user stories, constraints, context, architecture, API, data model, trade-offs, and open questions, scaled to complexity.

## 8. Planning

Write for an implementer who knows the language and framework but not this codebase, and who will take the path of least resistance when the plan is vague.

**Plan quality rules**

- Organize tasks around required behavior, not one task per layer.
- Record a short list of behavior that must be preserved.
- For each task, name existing code to reuse, modify, or delete.
- Map every new abstraction to a present requirement and its current consumers.
- Map every grown module to the responsibility it gains and why that cannot stay local. Shared infrastructure needs at least two current consumers with the same demonstrated need.
- Group tests by changed contract and active boundary; do not repeat the same CRUD matrix across layers.
- Plan tests at the module's interface, not past it.

**Task structure (persisted plans)**

- Inputs: what must be known or available first.
- Description: what to build, key decisions, constraints.
- Files: reuse, create, modify, delete - exact paths.
- New abstractions: name, present requirement, current consumers (empty when none).
- Grown modules: module, what it gains, why it cannot stay local (empty when none).
- Validation: tests grouped by changed contract and boundary, plus acceptance criteria.

Each task should take roughly 15-60 minutes. Size by what one implementer can finish and verify in one sitting:

| Size | Signal | Action |
|---|---|---|
| Too small | One mechanical edit, no behavior, no test | Merge with a neighbor |
| Right | One behavior, its tests, one validation run | Keep |
| Too large | Several behaviors, or a whole layer | Split by behavior, not by file |

Order by behavior and real dependencies. Do not prescribe code snippets - say what and how to verify, not how to type it.

**Two gates before presenting a plan**

- *Proportionality:* if the plan introduces shared infrastructure, unrelated behavior, or is substantially larger than the behavior changed, simplify it first. Growth in an oversized module counts as size too.
- *Challenge:* for plans that touch a data model, an API contract, several modules, or an oversized module, get two independent read-only reviews - one design review (fit, boundaries, contracts, ordering, phase/PR cut) and one critical challenge (assumptions, missing cases, scope creep, simpler alternatives). Fold in valid findings and summarize what changed. Run once per draft, not per annotation.

**Annotation cycle.** Present the draft, wait. When the human annotates it, re-read the whole document, address every note, and update the plan. Do not create tasks or implement. Every revision invalidates prior approval. The guard "do not implement yet" is sacred.

**Structured task creation.** Only after explicit approval, convert the plan into the structured task artifact. Verify:

- every task has a unique id, inputs, description, and validation;
- every dependency names an existing task, with no self-dependency;
- the dependency graph is acyclic - a topological sort succeeds;
- every task is reachable from the start, with no orphans;
- preserved behavior is short and explicit;
- file paths are specific, and every referenced path is real or explicitly created;
- validation is concrete and grouped by changed contract;
- the proportionality gate passes.

## 9. Implementation

**Before the first edit, review the plan critically.** Look for ambiguous tasks, missing paths or validation, conflicting tasks, wrong dependencies, capabilities the code already satisfies, duplicate ids/parsers/errors/schemas/test utilities, shared abstractions with fewer than two consumers, and tests that only validate a new wrapper. If planned machinery fails these checks, stop and return to planning with a smaller revision instead of forcing it through implementation.

**Execution styles** - ask when the human has not chosen:

- *Batched (default):* 3-5 tasks, then report what was done, test output, and anything unexpected; wait for feedback.
- *Autonomous:* all tasks in dependency order, continuous lint/type checks, stop only when blocked.
- *Delegated:* send eligible tasks to fresh subagents when the design is settled and the file just needs to be made; keep coupled, exploratory, or design-sensitive work in the main thread. Paste the design excerpt so the implementer makes no design decisions.

**Per task (TDD for behavior-changing code):**

1. Read the inputs and description.
2. Write failing tests that cover the validation criteria.
3. Run them and confirm they fail for the right reason.
4. Implement the minimum that makes them pass.
5. Refactor with tests green, then verify acceptance criteria.

For documentation, configuration, migration, or verification-only tasks, use the task's stated validation instead. Never skip "verify it fails", never write more code than the test needs, and never write implementation before tests for behavior-changing code.

**After each batch:** run the focused validation, inspect the diff for accidental or out-of-scope changes, and report deviations. Use the commit skill for commits - plan approval does not bypass its approval gate.

**Steering patterns:** cherry-pick items as directed, trim scope by skipping tasks, protect named interfaces and adapt callers, accept direct overrides, and on a revert respect the narrowed scope completely without salvaging the previous approach.

**Stop and ask** when: a test fails and cannot be fixed within two attempts; a dependency is not in the plan; an instruction is unclear; the plan conflicts with the codebase; the design - not just the implementation - needs to change; or verification keeps failing. Explain the blocker, show what was tried, and ask. Do not guess or work around it.

Minor deviations may be recorded inline when they change no approved behavior, scope, architecture, contract, or dependency. Material changes return to planning for renewed approval; design changes return to discovery.

## 10. Finish

Prerequisites: every planned task complete, no unresolved staged or unstaged changes, tests pass.

1. **Compare with the original scope and simplify before anything else.** Remove unrequested scope, duplicate concepts, single-consumer abstractions, and custom machinery that replaces sufficient platform behavior. If the implementation faithfully follows an unnecessarily large design, return to planning for a smaller approved plan.
2. **Update documentation** - README, API docs, changelog - through the commit workflow before final validation.
3. **Validate:** full test suite, type check, lint, build. Any failure returns to implementation.
4. **Comprehensive review, in rounds** - run the code-review skill over every changed file since the merge base, including tests, docs, and debug leftovers. Round 1 reviews the whole diff; each later round reviews only the previous round's fixes. A round with no blocking finding ends the loop; after three rounds without convergence, stop and ask. Blocking findings or findings needing user approval return to implementation; non-blocking items go to a follow-up list with a reason for leaving them.
5. **Prepare commits** - inspect the series, use the commit skill for anything uncommitted. Do not rewrite history by default; show the range and ask before rebasing an unpublished series.
6. **Completion summary** - feature, tests, type check, lint, review rounds and verdict, commit count, oversized modules touched (before and after), open follow-ups, and ready-for-PR yes/no. Open the PR only when ready and only with explicit approval.

## 11. Unattended runs (optional)

An unattended run executes an approved persisted plan to a draft PR without further questions. Use it only after the human authorizes each action.

**Start authorization** is one question that names every action: commit after each task and each review fix; adopt in-bounds autonomous decisions recorded in a decisions log; push the branch without force; open a draft PR; the batch budget; and the exclusions (merge, marking the PR ready, history rewrite). That answer is the explicit approval the commit and PR workflows require.

**After start, do not ask questions.** Look facts up. Anything covered by the authorization proceeds. Anything else goes to a fresh decision arbiter - a read-only subagent that grills the contradiction against the design, plan, prior decisions, and code, then recommends one answer with evidence. An in-bounds answer becomes a recorded decision with answer, reason, and source. An out-of-bounds answer stops the run.

**Bounds:**

1. Changing the approved goal or an agreed contract (public API, schema, data model).
2. Dropping or weakening acceptance criteria or tests.
3. Anything the authorization did not grant - new dependency, destructive operation.
4. Reopening a recorded decision or answering something explicitly marked as needing user approval.

**Loop:** select up to five unblocked tasks; implement each in a fresh subagent; commit each completed task; resolve blocked tasks through the arbiter; run a combined batch review plus full validation; commit the gate fixes; keep one-line progress reports and continue. Stop when the same task or test fails twice, the budget ends, the review stops converging, a secret scan hits, or an answer is out of bounds.

Keep the durable loop state and checkpoint discipline of the human-in-the-loop skill current before long commands and on cancellation, so a stopped run resumes without re-asking.

**Finish** runs the full finish sequence with the same no-questions policy: simplify, review in rounds until no blocking finding remains (each round reviews only the previous round's fixes), record decisions, run a one-time follow-up pass for non-blocking items (fix or log leave reasons), scan commits for secrets before pushing, then open a draft PR and report.

## 12. Failure modes and anti-patterns

| Failure | Symptom | Correction |
|---|---|---|
| Scope creep | Tasks with no requirement behind them | Map each task to a present requirement or delete it |
| Layer slicing | "All drivers, no tests" in one merge | Slice by behavior, end to end |
| Plan drift | Code no longer matches the approved plan | Stop; return to planning for a revised approval |
| Silent design change | An interface changed during implementation | Stop; reopen discovery |
| Test debt | "Tests in a follow-up" | Block the merge |
| Flag rot | A flag older than its removal date | Remove the flag or record a dated exception |
| Loop without exit | The same issue fixed three times | Escalate: reconsider the approach |
| Unverified done | Merge claimed from a build log | Require the evidence stage that matches the claim |
| Borrowed approval | A plan approval used to justify a commit or release | Re-ask at the commit and release gates |






## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.



## Copyright-safe standards references

Identifiers and clause numbers only -- no normative text reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |


## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

All rules in this skill default to MEDIUM unless marked CRITICAL or HIGH
in the rule ID -> clause map above.

## Deviation management

Any deviation must be recorded with: Rule ID, reason, file/location,
approver, and date. CRITICAL-rule deviations require safety-lead approval
and an impact assessment. Deviations are first-class artifacts, not comments.


## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.

