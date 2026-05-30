"""
Specific-topic suggestions for the lesson planner, keyed by year level.

These power the pill buttons under the "Specific topic" field on the lesson
create form. The free-text field is still authoritative — pills just help a
teacher pick a sensible topic for the year level they've chosen.

Editing this file is the supported way to change suggestions. Keep entries:
- Age-appropriate for the year level (no compound interest at Y2)
- Short and concrete (used as a chip label)
- NZ-flavoured where natural (KiwiSaver, GST, EFTPOS, koha)
"""

from __future__ import annotations

# Year level -> list of topic suggestions appropriate for that year.
TOPICS_BY_YEAR: dict[int, list[str]] = {
    1: [
        "Needs vs wants",
        "Coins and notes",
        "What is money for?",
        "Sharing and fair trades",
        "Saving for something special",
    ],
    2: [
        "Ways to earn money",
        "Saving a little each week",
        "Making change up to $20",
        "What's a bank account?",
        "Needs at home",
    ],
    3: [
        "Comparing prices",
        "Value for money",
        "Setting a small savings goal",
        "How a bank keeps money safe",
        "Where money comes from",
    ],
    4: [
        "Needs vs wants vs obligations",
        "Cash, EFTPOS and contactless",
        "Koha and gifting",
        "How advertising tries to influence us",
        "First bank account",
    ],
    5: [
        "Weekly budget for pocket money",
        "Opportunity cost: spend now vs save",
        "Online vs in-store prices",
        "Smart shopping choices",
        "Tracking savings towards a goal",
    ],
    6: [
        "How borrowing works",
        "Simple interest on small amounts",
        "Fixed vs variable costs at home",
        "Spotting online scams",
        "Comparing two ways to pay",
    ],
    7: [
        "SMART savings goals",
        "Comparing savings accounts",
        "GST basics",
        "Online scams targeting young people",
        "What is KiwiSaver?",
    ],
    8: [
        "Planning a class enterprise",
        "Compound interest (intro)",
        "Manaakitanga and money decisions",
        "Pricing for profit",
        "Reading receipts and statements",
    ],
    9: [
        "Compound interest in depth",
        "KiwiSaver: contributions and funds",
        "Comparing credit options",
        "Income tax and PAYE basics",
        "What insurance is for",
        "Spotting predatory lending",
    ],
    10: [
        "Evaluating an investment option",
        "Budgeting for flatting",
        "Predatory lending warning signs",
        "Reading a payslip",
        "Recognising scams (text, email, phone)",
        "Understanding student loans",
    ],
}


def topics_for_years(years: list[int]) -> list[str]:
    """Union of topics across the given year levels, preserving order and dedupe."""
    seen: set[str] = set()
    out: list[str] = []
    for y in years:
        for t in TOPICS_BY_YEAR.get(int(y), []):
            if t not in seen:
                seen.add(t)
                out.append(t)
    return out
