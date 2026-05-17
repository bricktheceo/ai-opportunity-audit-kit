#!/usr/bin/env python3
"""Lightweight website signal scanner for AI opportunity audits.

Usage:
  python3 scripts/site_signal_scanner.py https://example.com
  python3 scripts/site_signal_scanner.py https://example.com --format markdown
  python3 scripts/site_signal_scanner.py saved-page.html --from-file --format json

It intentionally does not crawl aggressively: one page fetch, simple text heuristics.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

SIGNALS = {
    "booking/scheduling": ["book", "schedule", "appointment", "calendar", "consultation"],
    "lead capture": ["contact", "quote", "estimate", "form", "call", "email"],
    "faq/support": ["faq", "questions", "help", "support", "how it works"],
    "reviews/social proof": ["review", "testimonial", "stars", "google rating", "trusted"],
    "pricing/qualification": ["pricing", "price", "packages", "plans", "financing"],
    "urgency/local service": ["emergency", "same day", "24/7", "near me", "local"],
}

IDEAS = {
    "booking/scheduling": "Booking assistant or appointment reminder workflow",
    "lead capture": "Lead qualification + instant response sequence",
    "faq/support": "FAQ chatbot with human handoff",
    "reviews/social proof": "Automated post-service review request",
    "pricing/qualification": "Quote/intake form that routes leads by fit and urgency",
    "urgency/local service": "Missed-call text-back and urgent lead triage",
}

PRIORITY = {
    "lead capture": 3,
    "booking/scheduling": 3,
    "urgency/local service": 3,
    "pricing/qualification": 2,
    "faq/support": 2,
    "reviews/social proof": 1,
}


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self.skip_stack: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "svg"}:
            self.skip_stack.append(tag)

    def handle_endtag(self, tag):
        if self.skip_stack and self.skip_stack[-1] == tag:
            self.skip_stack.pop()

    def handle_data(self, data):
        if not self.skip_stack:
            self.parts.append(data)


def normalize_text(html: str) -> str:
    parser = TextExtractor()
    parser.feed(html)
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip().lower()


def fetch(url: str) -> tuple[str, str]:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    req = urllib.request.Request(url, headers={"User-Agent": "BrickBotAuditKit/1.3"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return resp.read(800_000).decode("utf-8", errors="replace"), resp.geturl()


def score(text: str) -> list[dict[str, object]]:
    rows = []
    for category, terms in SIGNALS.items():
        hits = sorted({term for term in terms if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", text)})
        if hits:
            rows.append(
                {
                    "category": category,
                    "hits": hits,
                    "hit_count": len(hits),
                    "priority": PRIORITY[category],
                    "suggested_angle": IDEAS[category],
                }
            )
    rows.sort(key=lambda row: (-int(row["priority"]), -int(row["hit_count"]), str(row["category"])))
    return rows


def build_report(label: str, final_url: str, html: str) -> dict[str, object]:
    text = normalize_text(html)
    rows = score(text)
    return {
        "title": "AI Opportunity Signal Scan",
        "url": final_url,
        "domain": urlparse(final_url).netloc or label,
        "signal_count": len(rows),
        "signals": rows,
        "next_step": "Score ideas in templates/audit-scorecard.md and draft templates/deliverable-report.md",
    }


def render_text(report: dict[str, object]) -> str:
    lines = [str(report["title"]), f"URL: {report['url']}", f"Domain: {report['domain']}", ""]
    signals = report["signals"]
    if signals:
        for row in signals:  # type: ignore[assignment]
            lines.append(f"[+] {row['category']} (priority {row['priority']}/3): {', '.join(row['hits'])}")
            lines.append(f"    Suggested angle: {row['suggested_angle']}")
    else:
        lines.append("No strong signals found from one-page scan. Manual review recommended.")
    lines.extend(["", f"Next: {report['next_step']}"])
    return "\n".join(lines)


def render_markdown(report: dict[str, object]) -> str:
    lines = [f"# {report['title']}", "", f"- URL: `{report['url']}`", f"- Domain: `{report['domain']}`", ""]
    signals = report["signals"]
    if signals:
        lines.append("## Signals")
        lines.append("")
        for row in signals:  # type: ignore[assignment]
            lines.append(f"### {row['category']} — priority {row['priority']}/3")
            lines.append(f"- Hits: {', '.join(f'`{hit}`' for hit in row['hits'])}")
            lines.append(f"- Suggested angle: {row['suggested_angle']}")
            lines.append("")
    else:
        lines.append("No strong signals found from one-page scan. Manual review recommended.\n")
    lines.append(f"**Next:** {report['next_step']}")
    return "\n".join(lines)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scan one website page for AI automation opportunity signals.")
    parser.add_argument("target", help="URL to scan, or an HTML file when --from-file is set")
    parser.add_argument("--from-file", action="store_true", help="Read HTML from a local file instead of fetching a URL")
    parser.add_argument("--format", choices=("text", "markdown", "json"), default="text", help="Output format")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.from_file:
        path = Path(args.target)
        html = path.read_text(encoding="utf-8", errors="replace")
        final_url = path.name
    else:
        html, final_url = fetch(args.target)

    report = build_report(args.target, final_url, html)
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    elif args.format == "markdown":
        print(render_markdown(report))
    else:
        print(render_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
