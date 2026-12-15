---
name: kit-product
description: Product thinking before code. Use for new ideas, specs, feature planning, research recommendations and deciding whether something needs AI or an agent.
---

## Clarify
- Name the ambiguity and resolve it: user, problem, success metric, constraints.
- Experience first: choose user delight and fewer polished flows over implementation convenience.
- Offer 2-3 options with trade-offs, then recommend one. When a feature has no precedent or reshapes core architecture, explore 2-3 competing designs from first principles instead of patching onto old assumptions.

## Does it need an agent?
Look for: frequent repetitive work, much time spent syncing context, established standards to follow, budget or support, and a team that can still explain what it shipped and why.
Yes to 3 or more: consider it, scoped to a specific use case. Otherwise fix the process or use a script.

## Relationships (when several people share the product, e.g. money, teams, approvals)
- Map the people and what flows between them.
- Functional: who can see and control what?
- Social: how does it help them discuss and collaborate?
- Emotional: does it feel supportive or intrusive?
- If AI is involved: define its role, tone, and what stays under human control.

## Trust check before recommending
- Ability: evidence, alternatives, trade-offs and feasibility shown; assumptions tested.
- Benevolence: stakeholders' goals asked about; who absorbs the extra work.
- Integrity: risks and counter-evidence stated; who owns the outcome.

## Output
Put decisions and open questions in `docs/spec.md`. Never invent user research; mark unknowns.
