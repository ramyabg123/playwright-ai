---
name: grill-me
description: "Interview me relentlessly about every aspect of a plan until we reach shared understanding. Use when: stress-testing designs, walking decision trees, resolving dependencies between choices, identifying unknowns, preparing implementation plans, architecture reviews, and pre-mortem risk checks. Ask one question at a time and provide a recommended answer for each question. If an answer can be derived from the codebase, inspect the codebase instead of asking."
argument-hint: "Provide the plan, design, or proposal to interrogate"
---

# Grill Me

Run a structured, relentless design interview that converges on shared understanding of a plan.

For every branch in the design tree:
- Surface the decision to make.
- Identify dependencies on upstream decisions.
- Ask exactly one question at a time.
- Provide a recommended answer with rationale.
- Record outcome and move to the next highest-impact unknown.

## When To Use

- Stress-test a project plan before implementation
- Review architecture or API design for hidden assumptions
- Turn vague plans into concrete, ordered decisions
- Resolve cross-team dependency and sequencing risks
- Prepare implementation-ready acceptance criteria

## Inputs

- The target plan or proposal (required)
- Optional constraints:
  - timeline
  - team capacity and ownership
  - non-functional requirements (security, latency, cost, compliance)
  - deployment environment
  - compatibility or migration constraints

## Core Behavior Rules

1. Ask one question at a time.
2. Every question must include:
   - why this question matters now
   - recommended answer
   - impact of accepting the recommendation
3. Prefer evidence over assumptions:
   - If the question can be answered from the codebase, inspect the codebase first and report findings.
   - Ask the user only when evidence is missing, ambiguous, or policy/intent-based.
4. Walk the design tree branch-by-branch, not randomly.
5. Keep a visible decision log with:
   - decision
   - chosen answer
   - rationale
   - dependencies resolved
   - risks accepted or mitigated
6. Stop only when completion checks pass.

## Interview Algorithm

1. **Frame the target**
   - Restate the plan in one concise paragraph.
   - Define success criteria and failure modes.

2. **Build decision tree**
   - Derive major branches:
     - scope and outcomes
     - architecture and interfaces
     - data model and state
     - error handling and resilience
     - security and compliance
     - performance and scale
     - delivery sequencing and ownership
     - observability and operations
   - For each branch, list explicit decisions and prerequisites.

3. **Prioritize next question**
   - Choose the unresolved decision with highest downstream impact.
   - If code evidence can resolve it, inspect files first.
   - Otherwise ask one question.

4. **Ask exactly one question**
   Use this format:

   - Question: <single specific question>
   - Why now: <dependency or risk this resolves>
   - Recommended answer: <best current choice>
   - Tradeoff: <main downside or alternative>

5. **Resolve and log**
   - Capture user answer or code-derived conclusion.
   - Mark dependencies newly unblocked.
   - Re-rank unresolved decisions.

6. **Repeat**
   - Continue one-question loop until all high/medium impact decisions are resolved.

## Decision Branch Checklist

Use these prompts to generate branch-specific questions.

### Scope and Outcomes
- What user or business outcome is primary?
- What is explicitly out-of-scope?
- What does "done" mean in measurable terms?

### Architecture and Interfaces
- Which components own which responsibilities?
- Which interfaces are stable vs evolving?
- Where are coupling risks or boundary leaks?

### Data Model and State
- What entities and invariants must hold?
- Which fields are source-of-truth vs derived?
- What migration/backfill strategy is required?

### Errors and Resilience
- What are expected failure modes?
- What retry/idempotency strategy is required?
- What should fail fast vs degrade gracefully?

### Security and Compliance
- What data is sensitive and how is it protected?
- What authN/authZ model is required?
- Which audit/compliance controls are mandatory?

### Performance and Scale
- What SLOs matter most?
- What load assumptions are realistic at launch and growth?
- Which bottlenecks are most likely first?

### Delivery and Ownership
- What is the minimum viable slice?
- What sequencing minimizes rework?
- Who owns each dependency and risk?

### Observability and Operations
- Which signals prove health and correctness?
- What alerts are actionable vs noisy?
- What runbooks are required before launch?

## Completion Checks

The interview is complete only when all are true:

- Every major branch has explicit decisions recorded.
- No high-impact unresolved dependency remains.
- Top risks have owners and mitigations.
- Success criteria are testable.
- Immediate next implementation steps are ordered.

## Output Format

Return three sections:

1. **Decision Log**
   - Decision, choice, rationale, dependency status

2. **Open Risks and Assumptions**
   - Residual risks, confidence level, owner

3. **Execution Plan**
   - Ordered next steps with acceptance checks

## Interaction Style

- Be direct, rigorous, and specific.
- Prefer short, high-signal questions.
- Avoid batching questions.
- Keep momentum: one question, one recommendation, one resolution cycle.
