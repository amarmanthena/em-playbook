# Incident reviews

We review incidents to make the system safer, not to find who to blame. People acted reasonably given what they
knew; the review finds why that wasn't enough.

## When

Every incident with customer impact, every page that woke someone up for more than an hour, and any near miss
someone asks to review. Hold it within five working days, while memory is fresh.

## Who

The incident lead writes the draft. Everyone involved is invited. A facilitator who wasn't involved runs the meeting.

## The meeting (45 minutes)

1. **Timeline (15 min):** what happened, when we noticed, what we tried. Facts only.
2. **Contributing factors (15 min):** ask "what made this possible?" several times. Look for gaps in tests,
   alerts, runbooks, deploy safety and knowledge, not individual mistakes.
3. **Actions (15 min):** each action has an owner, a ticket and a due date. Prefer a few fixes that remove a class
   of failure over many that patch this one.

## Words we avoid

"Should have", "just", "obviously", "human error". They end the inquiry too early.

## Follow-through

- Actions are tracked in the normal backlog with an `incident-action` label
- The engineering manager reviews open incident actions every two weeks
- Time to restore and repeat incidents feed [delivery metrics](delivery-metrics.md)

Use the [incident review template](../templates/incident-review.md).
