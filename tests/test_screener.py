"""Tests for screener.py. Run them with: pytest"""

from screener import screen_company


def make_company(**changes):
    """A healthy, permissible company that passes every rule.

    Each test changes one or two numbers to break a single rule, so we
    know that rule is the reason for the result.
    """
    company = {
        "ticker": "TEST",
        "industry": "Software - Infrastructure",
        "market_cap": 1_000,
        "debt": 100,                 # 10% of market cap
        "cash_and_investments": 100, # 10% of market cap
        "receivables": 100,          # 10% of market cap
        "interest_income": 10,       # 1% of revenue
        "revenue": 1_000,
    }
    company.update(changes)
    return company


def rule_status(report, rule_name):
    """Find the status of one rule in a screening report."""
    for rule in report["rules"]:
        if rule["rule"] == rule_name:
            return rule["status"]
    raise AssertionError(f"No rule called {rule_name!r}")


def test_bank_fails():
    report = screen_company(make_company(industry="Banks - Diversified"))
    assert report["result"] == "FAIL"
    assert rule_status(report, "Business activity") == "FAIL"


def test_alcohol_company_fails():
    report = screen_company(make_company(industry="Beverages - Brewers"))
    assert report["result"] == "FAIL"
    assert rule_status(report, "Business activity") == "FAIL"


def test_40_percent_debt_fails():
    report = screen_company(make_company(debt=400))  # 400 / 1,000 = 40%
    assert report["result"] == "FAIL"
    assert rule_status(report, "Debt / market cap") == "FAIL"


def test_high_cash_fails():
    report = screen_company(make_company(cash_and_investments=500))  # 50%
    assert report["result"] == "FAIL"
    assert rule_status(report, "Cash & investments / market cap") == "FAIL"


def test_high_interest_income_fails():
    report = screen_company(make_company(interest_income=100))  # 10% of revenue
    assert report["result"] == "FAIL"
    assert rule_status(report, "Interest income / revenue") == "FAIL"


def test_low_debt_tech_company_passes():
    report = screen_company(make_company(industry="Software - Application", debt=50))
    assert report["result"] == "PASS"
    assert all(rule["status"] == "PASS" for rule in report["rules"])
