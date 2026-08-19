# Loop Engineering Starter Kit

This directory turns the Orange Book's concepts into a small, auditable loop contract.
It is intentionally platform-neutral: connect the contract to Codex, Claude Code, a CI
job, or another agent runner without changing the safety model.

## The loop

Each iteration follows five stages:

1. **Observe** — collect the current task, state, and evidence.
2. **Plan** — choose one bounded next action.
3. **Act** — produce a candidate artifact without publishing it.
4. **Verify** — run independent checks against explicit acceptance criteria.
5. **Decide** — stop, retry within budget, or request human review.

The producer must never grade its own work. The verifier is a separate role with its
own instructions and evidence requirements.

## Use

Validate the included example with Python 3.11 or newer:

```bash
python implementation/validate.py \
  implementation/examples/research-brief.loop.json
python -m unittest implementation/test_validate.py
```

Copy the example and change the task-specific fields. Keep these invariants:

- finite iteration, time, and cost budgets
- explicit success and stop conditions
- independent verification
- human approval before external side effects
- durable state for every iteration
- no secrets in the specification or state log

## Integration contract

An orchestrator should record one state entry per iteration containing:

- the observed inputs and their provenance
- the chosen action
- produced artifact references
- verifier evidence and verdict
- budget consumed and remaining
- the final decision

The orchestrator may automatically continue only when the action is reversible,
budgets remain, and no approval gate is triggered. Publishing, messaging, deletion,
financial activity, permission changes, and production deployment require approval.

## Adoption checklist

- [ ] Start with one measurable workflow.
- [ ] Define the artifact and acceptance criteria before selecting tools.
- [ ] Give the producer the minimum tools and permissions required.
- [ ] Make verification deterministic where possible.
- [ ] Test failure, timeout, budget exhaustion, and rejection paths.
- [ ] Run in a sandbox before connecting production systems.
- [ ] Review logs for sensitive data before retaining them.
- [ ] Assign a human owner and rollback procedure.

