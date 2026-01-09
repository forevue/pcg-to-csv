#!/usr/bin/env python3
"""
Extract the Plan Comptable Général (PCG) from the official ANC PDF
and output it as JSON or CSV.

Usage:
    uv run extract_pcg.py              # Output JSON
    uv run extract_pcg.py --csv        # Output CSV
    uv run extract_pcg.py --format csv # Output CSV
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

import httpx
import pdfplumber


PDF_URL = "https://www.anc.gouv.fr/files/anc/files/1_Normes_fran%C3%A7aises/Plans%20comptables/Plan-de-comptes-PCG-2025.pdf"
PDF_PATH = Path("Plan-de-comptes-PCG-2025.pdf")


def download_pdf():
    """Download the PDF if not already present."""
    if PDF_PATH.exists():
        print(f"Using cached PDF: {PDF_PATH}", file=sys.stderr)
        return

    print(f"Downloading PDF from {PDF_URL}...", file=sys.stderr)
    response = httpx.get(PDF_URL, follow_redirects=True)
    response.raise_for_status()
    PDF_PATH.write_bytes(response.content)
    print(f"Saved to {PDF_PATH}", file=sys.stderr)


def extract_accounts(pdf_path: Path) -> list[dict]:
    """Extract account numbers and names from the PDF."""
    accounts = []

    # Pattern to match account numbers (1-6 digits) followed by account name
    # Account numbers in PCG are typically 1-6 digits
    account_pattern = re.compile(r'^(\d{1,6})\s+(.+)$')

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if not text:
                continue

            for line in text.split('\n'):
                line = line.strip()
                if not line:
                    continue

                match = account_pattern.match(line)
                if match:
                    account_number = match.group(1)
                    account_name = match.group(2).strip()

                    # Skip if name looks like noise or is too short
                    if len(account_name) < 2:
                        continue

                    # Determine the class (first digit)
                    account_class = int(account_number[0])

                    # Determine level based on number of digits
                    level = len(account_number)

                    accounts.append({
                        "number": account_number,
                        "name": account_name,
                        "class": account_class,
                        "level": level,
                    })

    return accounts


def deduplicate_accounts(accounts: list[dict]) -> list[dict]:
    """Remove duplicate entries, keeping the first occurrence."""
    seen = set()
    unique = []
    for account in accounts:
        key = account["number"]
        if key not in seen:
            seen.add(key)
            unique.append(account)
    return unique


def output_json(accounts: list[dict]) -> None:
    """Output accounts as JSON."""
    output = {
        "source": PDF_URL,
        "description": "Plan Comptable Général (PCG) 2025 - France",
        "account_count": len(accounts),
        "accounts": accounts,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def output_csv(accounts: list[dict]) -> None:
    """Output accounts as CSV."""
    writer = csv.DictWriter(
        sys.stdout,
        fieldnames=["number", "name", "class", "level"],
        quoting=csv.QUOTE_MINIMAL,
    )
    writer.writeheader()
    writer.writerows(accounts)


def main():
    parser = argparse.ArgumentParser(
        description="Extract PCG chart of accounts from official PDF"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "csv"],
        default="json",
        help="Output format (default: json)"
    )
    parser.add_argument(
        "--csv",
        action="store_true",
        help="Output as CSV (shorthand for --format csv)"
    )
    args = parser.parse_args()

    output_format = "csv" if args.csv else args.format

    download_pdf()

    print("Extracting accounts from PDF...", file=sys.stderr)
    accounts = extract_accounts(PDF_PATH)

    print(f"Found {len(accounts)} raw entries", file=sys.stderr)

    accounts = deduplicate_accounts(accounts)
    print(f"After deduplication: {len(accounts)} unique accounts", file=sys.stderr)

    # Sort by account number
    accounts.sort(key=lambda x: x["number"].zfill(6))

    if output_format == "csv":
        output_csv(accounts)
    else:
        output_json(accounts)


if __name__ == "__main__":
    main()
