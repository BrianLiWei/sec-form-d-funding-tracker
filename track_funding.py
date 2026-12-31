#!/usr/bin/env python3
"""Fetch newly funded US operating startups from SEC EDGAR Form D via Apify (zero dependencies).

Requires APIFY_TOKEN in the environment. Never prints or logs the token.
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

ENDPOINT = (
    "https://api.apify.com/v2/acts/open-registry-labs~sec-form-d-startup-leads/"
    "run-sync-get-dataset-items"
)

CSV_FIELDS = [
    "filingDate",
    "companyName",
    "industryGroup",
    "totalAmountSoldUsd",
    "totalOfferingAmountUsd",
    "totalInvestors",
    "state",
    "city",
    "phoneNumber",
    "primaryExecutiveName",
    "primaryExecutiveTitle",
    "withinFiveYears",
    "leadScore",
    "edgarFilingUrl",
]


def parse_csv_arg(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def build_payload(args: argparse.Namespace) -> dict:
    payload: dict = {
        "lookbackDays": args.lookback_days,
        "excludePooledInvestmentFunds": not args.include_funds,
        "includeAmendments": args.include_amendments,
        "equityOnly": args.equity_only,
        "minAmountSoldUsd": args.min_sold,
        "maxResults": args.max_results,
    }
    if args.query:
        payload["query"] = args.query
    states = parse_csv_arg(args.states)
    if states:
        payload["states"] = states
    industries = parse_csv_arg(args.industries)
    if industries:
        payload["industryGroups"] = industries
    return payload


def fetch_items(token: str, payload: dict) -> list[dict]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"Apify API HTTP {exc.code}: {detail}") from exc
    if not isinstance(data, list):
        raise RuntimeError(f"Unexpected response shape: {type(data).__name__}")
    return data


def write_csv(items: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for item in items:
            writer.writerow({k: item.get(k, "") for k in CSV_FIELDS})


def fmt_usd(val: object) -> str:
    if isinstance(val, (int, float)):
        return f"${val:,.0f}"
    return ""


def write_markdown_digest(items: list[dict], path: str) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# SEC Form D Startup Funding Digest ({now})",
        "",
        f"Total operating startups: **{len(items)}**",
        "",
        "| Score | Company | Filed | Industry | Sold (USD) | State | Executive | Phone |",
        "| ---: | --- | --- | --- | ---: | --- | --- | --- |",
    ]
    for item in sorted(items, key=lambda x: x.get("leadScore") or 0, reverse=True):
        name = (item.get("companyName") or "N/A").replace("|", "\\|")
        url = item.get("edgarFilingUrl") or ""
        company_cell = f"[{name}]({url})" if url else name
        exec_name = (item.get("primaryExecutiveName") or "").replace("|", "\\|")
        exec_title = (item.get("primaryExecutiveTitle") or "").replace("|", "\\|")
        exec_cell = f"{exec_name} ({exec_title})" if exec_name and exec_title else exec_name
        lines.append(
            f"| {item.get('leadScore', '')} | {company_cell} | {item.get('filingDate', '')} | "
            f"{item.get('industryGroup', '')} | {fmt_usd(item.get('totalAmountSoldUsd'))} | "
            f"{item.get('state', '')} | {exec_cell} | {item.get('phoneNumber', '')} |"
        )
    lines.append("")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch SEC Form D startup funding leads via Apify.")
    parser.add_argument("--lookback-days", type=int, default=7, help="Days back to search (default: 7)")
    parser.add_argument("--query", help="Optional EFTS full-text keyword (e.g., AI, Robotics)")
    parser.add_argument("--states", help="Comma-separated 2-letter US state codes (e.g., CA,NY,TX)")
    parser.add_argument("--industries", help="Comma-separated SEC Form D industry groups")
    parser.add_argument("--min-sold", type=int, default=250000, help="Min amount sold in USD (default: 250000)")
    parser.add_argument("--equity-only", action="store_true", help="Keep only Equity offerings")
    parser.add_argument("--include-funds", action="store_true", help="Include Pooled Investment Funds/SPVs")
    parser.add_argument("--include-amendments", action="store_true", help="Include Form D/A amendments")
    parser.add_argument("--max-results", type=int, default=25, help="Max leads to return (default: 25)")
    parser.add_argument("--csv", default="sec_form_d_leads.csv", help="Output CSV path")
    parser.add_argument("--md", default="sec_form_d_digest.md", help="Output Markdown digest path")
    args = parser.parse_args()

    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        print("Error: set APIFY_TOKEN in your environment.", file=sys.stderr)
        return 1

    items = fetch_items(token, build_payload(args))
    write_csv(items, args.csv)
    write_markdown_digest(items, args.md)
    print(f"Saved {len(items)} SEC Form D startup leads to {args.csv} and {args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
