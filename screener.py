"""
Shariah stock screener: checks one company against the five rules in SPEC.md.

The main function is `screen_company`. It takes a dictionary of the company's
numbers and returns PASS, FAIL or REVIEW, plus the result of each rule so the
app can show the user *why*.

This file only does the screening. Getting the data (from yfinance or the
manual-entry tab) happens elsewhere, so the rules can be tested on their own.
"""

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

# Rule 1 word lists. We check whether any of these words appear in the
# company's industry label (for example Yahoo Finance's "Banks - Regional").
# Matching is done in lower case, so "Tobacco" and "tobacco" both match.

# Industries that are not permissible -> automatic FAIL.
PROHIBITED_INDUSTRY_WORDS = [
    "bank",        # conventional banking is built on interest (riba)
    "insurance",   # conventional insurance involves uncertainty (gharar) and interest
    "brewer",      # alcohol: "Beverages - Brewers"
    "winer",       # alcohol: "Beverages - Wineries & Distilleries"
    "distiller",   # alcohol
    "alcohol",
    "tobacco",
    "gambling",
    "casino",
]

# Industries that may involve prohibited activities -> REVIEW by a person.
REVIEW_INDUSTRY_WORDS = [
    "defense",     # US spelling used by Yahoo: "Aerospace & Defense"
    "defence",
    "lodging",     # Yahoo's label for hotels
    "hotel",       # hotels may serve alcohol or host gambling
]

# Rules 2-5 limits, as fractions (0.33 means 33%). A company must be
# strictly BELOW each limit to pass.
DEBT_LIMIT = 0.33          # Rule 2: debt / market cap
CASH_LIMIT = 0.33          # Rule 3: cash & investments / market cap
RECEIVABLES_LIMIT = 0.49   # Rule 4: receivables / market cap
INTEREST_LIMIT = 0.05      # Rule 5: interest income / revenue

PASS = "PASS"
FAIL = "FAIL"
REVIEW = "REVIEW"


# ---------------------------------------------------------------------------
# Rule 1: business activity
# ---------------------------------------------------------------------------

def check_business_activity(industry):
    """Rule 1: the company's main business must be permissible.

    - Banks, insurance, alcohol, tobacco and gambling FAIL.
    - Defence and hotels go to REVIEW, because they *may* involve
      prohibited activities and need a closer look.
    - If we don't know the industry, we can't judge it, so REVIEW.
    """
    rule = {"rule": "Business activity", "value": industry, "limit": None}

    if not industry:
        rule["status"] = REVIEW
        rule["reason"] = "Industry is unknown, so it needs a manual check."
        return rule

    industry_lower = industry.lower()

    for word in PROHIBITED_INDUSTRY_WORDS:
        if word in industry_lower:
            rule["status"] = FAIL
            rule["reason"] = f"'{industry}' is a prohibited industry."
            return rule

    for word in REVIEW_INDUSTRY_WORDS:
        if word in industry_lower:
            rule["status"] = REVIEW
            rule["reason"] = f"'{industry}' may involve prohibited activities."
            return rule

    rule["status"] = PASS
    rule["reason"] = f"'{industry}' is a permissible industry."
    return rule


# ---------------------------------------------------------------------------
# Rules 2-5: financial ratios
# ---------------------------------------------------------------------------

def check_ratio(rule_name, top, bottom, limit):
    """Shared check for rules 2-5: is top / bottom below the limit?

    For example, Rule 2 is debt / market cap below 33%, so
    top = debt, bottom = market cap, limit = 0.33.

    If a number is missing (None), or the bottom is zero or negative,
    we can't work out the ratio, so the rule is REVIEW instead of
    guessing.
    """
    rule = {"rule": rule_name, "value": None, "limit": limit}

    if top is None or bottom is None or bottom <= 0:
        rule["status"] = REVIEW
        rule["reason"] = "Data is missing, so this rule needs a manual check."
        return rule

    ratio = top / bottom
    rule["value"] = ratio

    if ratio < limit:
        rule["status"] = PASS
        rule["reason"] = f"{ratio:.1%} is below the {limit:.0%} limit."
    else:
        rule["status"] = FAIL
        rule["reason"] = f"{ratio:.1%} is not below the {limit:.0%} limit."
    return rule


def check_debt(debt, market_cap):
    """Rule 2: debt / market cap must be below 33%.

    Islam prohibits riba (interest). Most debt involves paying interest,
    so companies that rely heavily on borrowing are excluded.
    """
    return check_ratio("Debt / market cap", debt, market_cap, DEBT_LIMIT)


def check_cash(cash_and_investments, market_cap):
    """Rule 3: cash & investments / market cap must be below 33%.

    Large amounts of cash are usually held in interest-earning accounts,
    so this is limited too.
    """
    return check_ratio(
        "Cash & investments / market cap", cash_and_investments, market_cap, CASH_LIMIT
    )


def check_receivables(receivables, market_cap):
    """Rule 4: receivables / market cap must be below 49%.

    Receivables are money owed to the company. A share should mainly
    represent real business assets, not debts, because trading debt like
    a product isn't allowed.
    """
    return check_ratio(
        "Receivables / market cap", receivables, market_cap, RECEIVABLES_LIMIT
    )


def check_interest_income(interest_income, revenue):
    """Rule 5: interest income / revenue must be below 5%.

    A small amount of interest income is tolerated, but investors should
    give that share of their dividends to charity (purification).
    """
    rule = check_ratio(
        "Interest income / revenue", interest_income, revenue, INTEREST_LIMIT
    )
    # If the company passes, tell the user how much to purify.
    if rule["status"] == PASS and rule["value"] > 0:
        rule["reason"] += (
            f" Purify {rule['value']:.2%} of dividends by giving it to charity."
        )
    return rule


# ---------------------------------------------------------------------------
# Putting it together
# ---------------------------------------------------------------------------

def screen_company(company):
    """Screen one company against all five rules.

    `company` is a dictionary like:
        {
            "ticker": "AAPL",
            "industry": "Consumer Electronics",
            "market_cap": 3_000_000_000_000,
            "debt": 100_000_000_000,
            "cash_and_investments": 60_000_000_000,
            "receivables": 50_000_000_000,
            "interest_income": 3_000_000_000,
            "revenue": 390_000_000_000,
        }
    Any missing value can be left out or set to None.

    Returns a dictionary with:
        "ticker": the ticker
        "result": "PASS", "FAIL" or "REVIEW"
        "rules":  a list with the outcome of each of the five rules
    """
    market_cap = company.get("market_cap")

    rules = [
        check_business_activity(company.get("industry")),
        check_debt(company.get("debt"), market_cap),
        check_cash(company.get("cash_and_investments"), market_cap),
        check_receivables(company.get("receivables"), market_cap),
        check_interest_income(company.get("interest_income"), company.get("revenue")),
    ]

    statuses = [rule["status"] for rule in rules]

    # Overall result:
    # - FAIL if any rule is broken (one broken rule is enough).
    # - Otherwise REVIEW if any rule needs a person to look closer
    #   (borderline industry or missing data).
    # - Otherwise PASS: all five rules passed.
    if FAIL in statuses:
        result = FAIL
    elif REVIEW in statuses:
        result = REVIEW
    else:
        result = PASS

    return {"ticker": company.get("ticker"), "result": result, "rules": rules}


# ---------------------------------------------------------------------------
# Quick example: run `python screener.py`
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Made-up numbers, just to show how the function works.
    example = {
        "ticker": "EXAMPLE",
        "industry": "Software - Infrastructure",
        "market_cap": 1_000_000,
        "debt": 200_000,
        "cash_and_investments": 150_000,
        "receivables": 100_000,
        "interest_income": 10_000,
        "revenue": 500_000,
    }

    report = screen_company(example)
    print(f"{report['ticker']}: {report['result']}")
    for rule in report["rules"]:
        print(f"  [{rule['status']}] {rule['rule']}: {rule['reason']}")
