#!/usr/bin/env python3
"""MCP Config Generator & Standby Latency Tester for API Scope's 5 Live Data APIs.

Usage:
    python client.py --print-config claude
    python client.py --print-config cursor
    export APIFY_TOKEN="apify_api_..."
    python client.py --smoke-test
"""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request

ACTOR_LIST = [
    "api_scope/career-site-ats-jobs-api",
    "api_scope/shopify-woocommerce-stores-leads",
    "api_scope/contact-details-tech-stack-scraper",
    "api_scope/google-ads-transparency-scraper-api",
    "api_scope/google-trends-fast-breakouts-api",
]

TEST_ENDPOINTS = [
    ("trends", "https://api-scope--google-trends-fast-breakouts-api.apify.actor", {"geos": ["US"], "limit": 2}),
    ("ats_jobs", "https://api-scope--career-site-ats-jobs-api.apify.actor", {"mode": "jobs", "query": "python", "limit": 2}),
    ("ecom_stores", "https://api-scope--shopify-woocommerce-stores-leads.apify.actor", {"platform": "shopify", "only_with_email": True, "limit": 2}),
    ("tech_stack", "https://api-scope--contact-details-tech-stack-scraper.apify.actor", {"domains": ["shopify.com"], "fetch_contact_page": False}),
]


def build_mcp_config(token_placeholder: str = "YOUR_APIFY_TOKEN") -> dict:
    return {
        "mcpServers": {
            "api-scope": {
                "command": "npx",
                "args": ["-y", "@apify/actors-mcp-server", "--actors", ",".join(ACTOR_LIST)],
                "env": {"APIFY_TOKEN": token_placeholder},
            }
        }
    }


def smoke_test(token: str) -> None:
    print(f"{'API':<14} {'Latency':>10} {'Rows':>6}  Status")
    print("-" * 46)
    for name, url, payload in TEST_ENDPOINTS:
        t0 = time.perf_counter()
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=45) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        ms = (time.perf_counter() - t0) * 1000.0
        n = len(data.get("items") or [])
        print(f"{name:<14} {ms:>8.0f}ms {n:>6}  OK")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate MCP config and test API Scope Standby latency.")
    ap.add_argument("--print-config", choices=["claude", "cursor"], default="", help="Print JSON snippet")
    ap.add_argument("--smoke-test", action="store_true", help="Benchmark live Standby HTTP endpoints")
    args = ap.parse_args()

    if args.print_config:
        cfg = build_mcp_config(os.environ.get("APIFY_TOKEN", "YOUR_APIFY_TOKEN"))
        target = "claude_desktop_config.json" if args.print_config == "claude" else ".cursor/mcp.json"
        print(f"# Paste into {target}:")
        print(json.dumps(cfg, indent=2))

    if args.smoke_test:
        token = os.environ.get("APIFY_TOKEN", "").strip()
        if not token:
            raise SystemExit("Set APIFY_TOKEN first (free trial: https://apify.com/api_scope)")
        smoke_test(token)

    if not args.print_config and not args.smoke_test:
        print(json.dumps(build_mcp_config(), indent=2))


if __name__ == "__main__":
    main()
