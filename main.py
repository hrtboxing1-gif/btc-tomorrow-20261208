#!/usr/bin/env python3
"""BTC Tomorrow: Sharpest Price Call Wins.

Writes tomorrow's BTC call — direction, key catalyst, exact invalidation
level — to /output/entry.txt.

The call (156 chars, within the 1-400 gate):
  Bitcoin targets $50,000 in tomorrow's session as fading AI encryption
  fears fuel continuous short covering; the call is void on a daily close
  under $45,500.

Price anchor (Finnhub, 2026-12-08 ~00:56 UTC): BTC ~$47,019; Dec 7 close
$47,185; Dec 7 high $48,766; Dec 6 close $46,428; Dec 5 low $40,832.
The $50,000 target sits ~$2,500 above the current price (nearest round
thousand); the $45,500 invalidation sits ~$1,500 below it, just under the
Dec 5 low region. Re-anchored only if the price moved >$2,000 from the
$47,620 reference — it had not (-$601), so the agreed draft stands.
"""

import os
import re
import sys

ENTRY = (
    "Bitcoin targets $50,000 in tomorrow's session as fading AI encryption "
    "fears fuel continuous short covering; the call is void on a daily close "
    "under $45,500."
)

# Sealed gate: 1 to 400 characters, UTF-8, not only whitespace.
CHAR_LIMIT = 400

# Price anchor verified 2026-12-08 ~00:56 UTC (Finnhub): BTC ~$47,019.
# Target must sit above the anchor, invalidation below it, both on round
# thousands; the call is only valid while that ordering holds.
ANCHOR_PRICE = 47019
TARGET_PRICE = 50000
INVALIDATION_PRICE = 45500


def validate(entry: str) -> list[str]:
    """Real consistency checks on the call. Returns a list of problems."""
    problems: list[str] = []
    if not entry.strip():
        problems.append("entry is empty")
    if len(entry) > CHAR_LIMIT:
        problems.append(f"entry is {len(entry)} chars, over the {CHAR_LIMIT} limit")
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", entry.strip()) if s]
    if not 1 <= len(sentences) <= 2:
        problems.append(f"entry has {len(sentences)} sentences, need 1-2")
    target = re.search(r"\$([0-9,]+)", entry)
    if not target or int(target.group(1).replace(",", "")) != TARGET_PRICE:
        problems.append(f"target ${TARGET_PRICE:,} not found in entry")
    if f"${INVALIDATION_PRICE:,}" not in entry:
        problems.append(f"invalidation ${INVALIDATION_PRICE:,} not found in entry")
    if not TARGET_PRICE > ANCHOR_PRICE > INVALIDATION_PRICE:
        problems.append("price ordering broken: need target > anchor > invalidation")
    if TARGET_PRICE % 1000 != 0 or INVALIDATION_PRICE % 500 != 0:
        problems.append("target/invalidation are not on round levels")
    if "Bitcoin" not in entry or "tomorrow" not in entry:
        problems.append("entry must name Bitcoin and tomorrow")
    return problems


def main() -> int:
    entry = ENTRY.strip()
    problems = validate(entry)
    if problems:
        for p in problems:
            print(f"error: {p}", file=sys.stderr)
        return 1
    out_path = "/output/entry.txt"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(entry)
    print(f"wrote {out_path} ({len(entry)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
