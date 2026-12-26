# US and India handoffs

A 10 to 13 hour gap can mean the work never stops, or it can mean every question costs a day. The difference is
almost entirely in the handoff.

## Principles

1. **Default to written.** Decisions, context and blockers live in the ticket or the channel, never only in a call.
2. **Protect the overlap.** The one to two hours both sides are awake are for conversation, not status reading.
3. **Unblock before you log off.** Answering the other side's open questions is the last task of the day.
4. **One owner per piece of work at a time.** Handing over means saying so explicitly.
5. **Rotate the inconvenient hours.** If a meeting must be early or late for someone, it isn't always the same people.

## The daily rhythm

| When (US Pacific) | When (India) | What happens |
|---|---|---|
| 7:30 to 9:00 AM | 9:00 to 10:30 PM | Overlap window: live questions, pairing, design talk. Optional for India after 9 PM. |
| End of US day | Start of India day | US posts a handoff note per active workstream |
| End of India day | Start of US day | India posts a handoff note; US reads it before standup |

Async standup in the team channel replaces a daily call for whichever side is outside working hours.

## The handoff note

Use the [template](../templates/handoff-note.md). It takes five minutes and saves a day. The test: could someone pick
this up without messaging you?

- **State:** what's done, what's in progress, the branch or PR
- **Next step:** the very next thing to do
- **Open questions:** each one tagged to a person, with what you'd do if nobody answers
- **Watch out for:** anything surprising you found

## Decisions across time zones

- Post a proposal with a decision date at least one full day ahead, so both sides get a working day to respond.
- Silence by the decision date means agreement. Say so in the post.
- Record the outcome as an ADR ([template](../templates/adr.md)) when it affects architecture.

## Signs it isn't working

- PRs wait more than one working day for a first review
- The same questions come up in the overlap window every week
- One side hears about decisions after they're made
- People regularly work into their night to catch the other side

When you see these, fix the handoff before adding meetings.
