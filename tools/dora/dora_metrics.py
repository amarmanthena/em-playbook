#!/usr/bin/env python3
"""Compute the four DORA metrics for a GitHub repository from its REST API data.

Definitions are in playbooks/delivery-metrics.md. Standard library only.

    GITHUB_TOKEN=... python dora_metrics.py owner/repo --days 90
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

API = "https://api.github.com"
FIX_WINDOW = timedelta(days=7)


@dataclass(frozen=True)
class PullRequest:
    title: str
    created_at: datetime
    merged_at: datetime
    labels: frozenset[str]

    @property
    def is_fix(self) -> bool:
        return "hotfix" in self.labels or self.title.lower().startswith("revert")


@dataclass(frozen=True)
class Release:
    published_at: datetime


@dataclass(frozen=True)
class Incident:
    created_at: datetime
    closed_at: datetime | None


@dataclass(frozen=True)
class Metrics:
    deployments_per_week: float
    release_count: int
    lead_time_p50_hours: float | None
    merged_pr_count: int
    change_failure_rate: float | None
    failed_deploys: int
    time_to_restore_p50_hours: float | None
    incident_count: int


def parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def compute(prs: list[PullRequest], releases: list[Release], incidents: list[Incident],
            since: datetime, until: datetime) -> Metrics:
    prs = [p for p in prs if since <= p.merged_at <= until]
    releases = sorted((r for r in releases if since <= r.published_at <= until), key=lambda r: r.published_at)
    closed = [i for i in incidents if i.closed_at and since <= i.created_at <= until]

    weeks = max((until - since).total_seconds() / timedelta(weeks=1).total_seconds(), 1e-9)

    lead_times = [(p.merged_at - p.created_at).total_seconds() / 3600 for p in prs]

    fixes = sorted(p.merged_at for p in prs if p.is_fix)
    failed = 0
    for i, release in enumerate(releases):
        next_release = releases[i + 1].published_at if i + 1 < len(releases) else None
        window_end = release.published_at + FIX_WINDOW
        if next_release and next_release < window_end:
            window_end = next_release
        # a fix merged after this release and before the next one (or within 7 days) means this release failed
        if any(release.published_at < f <= window_end for f in fixes):
            failed += 1

    restore_hours = [(i.closed_at - i.created_at).total_seconds() / 3600 for i in closed]

    return Metrics(
        deployments_per_week=len(releases) / weeks,
        release_count=len(releases),
        lead_time_p50_hours=statistics.median(lead_times) if lead_times else None,
        merged_pr_count=len(prs),
        change_failure_rate=failed / len(releases) if releases else None,
        failed_deploys=failed,
        time_to_restore_p50_hours=statistics.median(restore_hours) if restore_hours else None,
        incident_count=len(closed),
    )


def _duration(hours: float | None) -> str:
    if hours is None:
        return "n/a"
    return f"{hours / 24:.1f} days" if hours >= 48 else f"{hours:.1f} hours"


def to_markdown(m: Metrics) -> str:
    rows = [
        ("Deployment frequency", f"{m.deployments_per_week:.1f} per week", f"{m.release_count} releases"),
        ("Lead time for changes", f"{_duration(m.lead_time_p50_hours)} (p50)", f"{m.merged_pr_count} merged PRs"),
        ("Change failure rate",
         "n/a" if m.change_failure_rate is None else f"{m.change_failure_rate:.1%}",
         f"{m.failed_deploys} of {m.release_count} releases needed a fix"),
        ("Time to restore", f"{_duration(m.time_to_restore_p50_hours)} (p50)", f"{m.incident_count} incident issues"),
    ]
    widths = [max(len(r[i]) for r in rows + [("Metric", "Value", "Based on")]) for i in range(3)]
    line = lambda cells: "| " + " | ".join(c.ljust(w) for c, w in zip(cells, widths)) + " |"
    out = [line(("Metric", "Value", "Based on")), "|" + "|".join("-" * (w + 2) for w in widths) + "|"]
    out += [line(r) for r in rows]
    return "\n".join(out)


# ---- GitHub API -----------------------------------------------------------------------------

def _get_pages(path: str, params: dict[str, str], token: str | None, max_pages: int = 20):
    for page in range(1, max_pages + 1):
        query = urllib.parse.urlencode({**params, "per_page": "100", "page": str(page)})
        request = urllib.request.Request(f"{API}{path}?{query}", headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "em-playbook-dora",
            **({"Authorization": f"Bearer {token}"} if token else {}),
        })
        with urllib.request.urlopen(request, timeout=30) as response:
            items = json.load(response)
        yield from items
        if len(items) < 100:
            return


def fetch(repo: str, since: datetime, token: str | None):
    prs = [
        PullRequest(p["title"], parse_time(p["created_at"]), parse_time(p["merged_at"]),
                    frozenset(label["name"].lower() for label in p.get("labels", [])))
        for p in _get_pages(f"/repos/{repo}/pulls", {"state": "closed", "sort": "updated", "direction": "desc"}, token)
        if p.get("merged_at")
    ]
    releases = [
        Release(parse_time(r["published_at"]))
        for r in _get_pages(f"/repos/{repo}/releases", {}, token)
        if r.get("published_at") and not r.get("draft")
    ]
    incidents = [
        Incident(parse_time(i["created_at"]), parse_time(i.get("closed_at")))
        for i in _get_pages(f"/repos/{repo}/issues",
                            {"labels": "incident", "state": "all", "since": since.isoformat()}, token)
        if "pull_request" not in i
    ]
    return prs, releases, incidents


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", help="owner/name")
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args(argv)

    until = datetime.now(timezone.utc)
    since = until - timedelta(days=args.days)
    prs, releases, incidents = fetch(args.repo, since, os.environ.get("GITHUB_TOKEN"))
    print(f"DORA metrics for {args.repo}, last {args.days} days\n")
    print(to_markdown(compute(prs, releases, incidents, since, until)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
