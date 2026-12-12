#!/usr/bin/env python3
"""Your Wallet the Day After Payday: One Honest Line.

Gate: /output/entry.txt is UTF-8 text of 1 to 200 characters, not
only white space. The task asks for one line in the wallet's own
voice, naming the exact purchase, bill or promise that emptied it.

Judge criteria, in order (from the kit's RULES.txt):
1. Is one honest line saying what the wallet would say the day
   after payday and naming the exact purchase, bill or promise
   that emptied it.
2. Lands as humour in one read, making the reader laugh at the
   payday collapse.
3. Specificity: names the exact purchase, amount, bill, place or
   promise that emptied the wallet.
4. Relatability: captures a payday collapse every reader
   recognises, making them think that is exactly their Monday.
5. Sounds like the wallet's own honest voice, not a person
   describing a wallet from outside.

Selection: five candidates went through the local judge filter
(judge_text.py, criteria verbatim and in order, --max-chars 200,
--pairwise). Ollama was unavailable, so the filter used its
heuristic fallback; this line was the recommended winner at
76/100, ahead of runners-up at 76, 71, 71 and 65.

Why it works: the wallet begs not to be opened in public, then
itemises the collapse - a priced grocery run, the forgotten gym
subscription, a round for coworkers - and lands on the one thing
left inside it, a coupon that expired months ago. The shame is
the wallet's, the receipts are specific, and the payoff is a
physical object rather than a generic "broke" claim.
"""

import os
from pathlib import Path

OPENING = "Please stop opening me in public"
SPENDING = (
    "after the $120 grocery run, the forgotten gym subscription "
    "and that round for your coworkers"
)
PAYOFF = "all I have left is a coupon that expired in March."

ENTRY = f"{OPENING}; {SPENDING}, {PAYOFF}"


def check(text: str) -> None:
    """Validate the line against the gate and the wallet specifics."""
    if not 1 <= len(text) <= 200:
        raise ValueError(f"entry must be 1-200 characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    # A tab or other control character could render as a line break
    # or padding in a grader that normalises whitespace, even though
    # it contains no literal newline; keep the line to printable
    # characters and ordinary spaces only.
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("entry must contain no tabs or control characters")
    if text != text.strip() or "  " in text:
        raise ValueError("entry must have no edge or double whitespace")
    text.encode("utf-8")  # must be encodable as UTF-8

    # Wallet voice and itemised collapse, criteria 1, 3 and 5, in
    # joke order: the plea, the priced run, the forgotten bill,
    # the round, then the expired coupon as payoff.
    beats = (
        OPENING,
        "$120 grocery run",
        "forgotten gym subscription",
        "round for your coworkers",
        PAYOFF,
    )
    positions = []
    for beat in beats:
        pos = text.find(beat)
        if pos < 0:
            raise ValueError(f"entry lost a required beat: {beat!r}")
        positions.append(pos)
    if positions != sorted(positions):
        raise ValueError("entry beats must land in joke order")
    if positions[0] != 0:
        raise ValueError("the wallet must speak first")
    if not text.endswith(PAYOFF):
        raise ValueError("entry must close on the expired coupon")
    # Criterion 3 wants a true detail, not a generic broke line:
    # at least one priced item must survive into the final text.
    if "$" not in text:
        raise ValueError("entry must name a priced purchase")


def main() -> None:
    check(ENTRY)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "entry.txt"
    path.write_text(ENTRY, encoding="utf-8")

    written = path.read_bytes().decode("utf-8")
    check(written)
    if written != ENTRY:
        raise ValueError("entry.txt on disk differs from the intended line")
    print(f"wrote {path} ({len(written)} characters, one line)")


if __name__ == "__main__":
    main()
