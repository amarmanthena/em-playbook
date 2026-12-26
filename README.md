# em-playbook

[![ci](https://github.com/amarmanthena/em-playbook/actions/workflows/ci.yml/badge.svg)](https://github.com/amarmanthena/em-playbook/actions/workflows/ci.yml)
[![release](https://img.shields.io/github/v/release/amarmanthena/em-playbook)](https://github.com/amarmanthena/em-playbook/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

The practices I use to run distributed engineering teams, written down so a team can adopt them, argue with them,
and change them. Plus a small tool that measures delivery with the four DORA metrics from GitHub data.

## Why it exists

Most of what makes a team effective isn't code: how work changes hands across time zones, how people grow, how
incidents turn into learning, and how you know delivery is getting better. These pages are short on purpose.
Each one is a starting point a team can make its own in an afternoon.

## Playbooks

| Page | Use it for |
|---|---|
| [One-on-ones](playbooks/one-on-ones.md) | A weekly 1:1 that's about the person, not status |
| [US and India handoffs](playbooks/us-india-handoffs.md) | Working across a 10 to 13 hour gap without losing a day |
| [Onboarding: first 30, 60, 90 days](playbooks/onboarding-30-60-90.md) | Getting a new engineer to a real first change in week one |
| [Incident reviews](playbooks/incident-review.md) | Blameless reviews that produce fixes, not documents |
| [Delivery metrics](playbooks/delivery-metrics.md) | Using DORA metrics to learn, without turning them into targets |

## Templates

Copy these into your wiki or repo: [1:1 doc](templates/one-on-one.md), [handoff note](templates/handoff-note.md),
[incident review](templates/incident-review.md), [architecture decision record](templates/adr.md).

## DORA metrics from GitHub

`tools/dora` reads a repository's merged pull requests, releases and incident issues through the GitHub REST API
and reports deployment frequency, lead time for changes, change failure rate and time to restore. It uses only the
Python standard library.

```bash
export GITHUB_TOKEN=...            # read-only token
python tools/dora/dora_metrics.py owner/repo --days 90
```

Example output (illustrative numbers):

```
| Metric                | Value            | Based on                      |
|-----------------------|------------------|-------------------------------|
| Deployment frequency  | 3.2 per week     | 41 releases                   |
| Lead time for changes | 38.4 hours (p50) | 212 merged PRs                |
| Change failure rate   | 7.3%             | 3 of 41 releases needed a fix |
| Time to restore       | 4.1 hours (p50)  | 6 incident issues             |
```

See [delivery metrics](playbooks/delivery-metrics.md) for how each number is defined and its blind spots.
Run the tests with `python -m unittest discover -s tools/dora/tests`.

## License

MIT. Take what's useful.
