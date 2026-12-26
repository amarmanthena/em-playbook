# Delivery metrics

The four DORA metrics tell a team whether it's getting faster and safer at the same time. They are for the team to
learn from, never for ranking teams or people. Once a metric becomes a target, people optimise the number.

## Definitions used by `tools/dora`

| Metric | Definition here | Blind spot |
|---|---|---|
| Deployment frequency | Published GitHub releases per week | Teams that deploy without releases need another source, such as deployments or tags |
| Lead time for changes | Median time from a PR opening to merging | Doesn't include time before the PR opens or after merge until deploy |
| Change failure rate | Share of releases followed by a fix PR (labelled `hotfix` or titled `Revert`) within 7 days | Depends on consistent labelling |
| Time to restore | Median time from an issue labelled `incident` opening to closing | Only as good as the incident issues |

## How to use them

- Look at trends over a quarter, not week-to-week noise.
- Pair each number with a question: if lead time grew, is it review wait, CI time, or bigger PRs?
- Share them in the team retro first, before anyone outside the team sees them.
- Change one thing at a time and watch the effect for a few weeks.

## Healthy companions

Numbers alone miss the human side. Each quarter also ask the team, on a 1 to 5 scale: how easy is it to ship a
change, and how sustainable is our pace?
