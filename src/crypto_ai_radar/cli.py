from __future__ import annotations

import argparse
import sys
from pathlib import Path

from crypto_ai_radar.config import load_config
from crypto_ai_radar.notifications import send_webhook
from crypto_ai_radar.radar import run_radar
from crypto_ai_radar.render import render_markdown, write_report_files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="crypto-radar")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Collect data, score opportunities, and write reports.")
    run_parser.add_argument("--config", default="config.yaml", help="Path to config YAML.")
    run_parser.add_argument("--notify", action="store_true", help="Send report to configured webhook.")
    run_parser.add_argument("--no-llm", action="store_true", help="Disable optional LLM summary even if configured.")
    run_parser.add_argument("--print", action="store_true", help="Print markdown report to stdout.")

    doctor_parser = subparsers.add_parser("doctor", help="Run a lightweight API/config check.")
    doctor_parser.add_argument("--config", default="config.yaml", help="Path to config YAML.")

    args = parser.parse_args(argv)

    if args.command == "run":
        return run_command(args)
    if args.command == "doctor":
        return doctor_command(args)
    return 2


def run_command(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    report = run_radar(config, use_llm=not args.no_llm)
    paths = write_report_files(report, config["output_dir"])
    markdown = render_markdown(report)

    if args.print:
        print(markdown)

    if args.notify:
        ok, detail = send_webhook(config.get("notifications", {}), "Crypto AI Opportunity Radar", markdown)
        if not ok:
            print(f"notification skipped: {detail}", file=sys.stderr)
        else:
            print(f"notification: {detail}")

    print(f"report: {paths['latest_markdown']}")
    print(f"json: {paths['latest_json']}")
    return 0


def doctor_command(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    report = run_radar(config, use_llm=False)
    failed = [status for status in report.source_status if not status.ok and "watchlist" not in status.name.lower()]
    print(f"generated_at: {report.generated_at}")
    for status in report.source_status:
        marker = "OK" if status.ok else "WARN"
        print(f"{marker} {status.name}: {status.detail}")
    print(f"funding_candidates: {len(report.funding)}")
    print(f"yield_candidates: {len(report.yields)}")
    print(f"output_dir: {Path(config['output_dir'])}")
    return 1 if failed else 0
