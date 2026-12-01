# Shariah Stock Screener — Project Spec

## What it does
A web app that checks whether a company's shares meet common Shariah (Islamic finance) screening rules. You type in stock tickers and get a clear PASS, FAIL or REVIEW result for each company, with the reasons behind it.

## Who it's for
Muslim investors, especially students and first-time investors, who want to invest in line with their faith but find existing screening services expensive, confusing, or unclear about why a stock passes or fails.

## Why we're building it
We're interested in finance and economics, and as Muslims we wanted to understand how Islamic investing actually works. Building a screener let us learn how companies' finances work, how Shariah rules are applied to modern businesses, and how to turn that into a tool other people can use.

## The screening rules
1. **Business activity:** the company's main business must be permissible. Conventional banks, insurance, alcohol, tobacco and gambling fail. Industries like defence and hotels are flagged for review, because they may involve prohibited activities.
2. **Debt / market cap: below 33%.** Islam prohibits riba (interest). Most debt involves paying interest, so companies that rely heavily on borrowing are excluded.
3. **Cash & investments / market cap: below 33%.** Large amounts of cash are usually held in interest-earning accounts, so this is limited too.
4. **Receivables / market cap: below 49%.** Receivables are money owed to the company. A share should mainly represent real business assets, not debts, because trading debt like a product isn't allowed.
5. **Interest income / revenue: below 5%.** A small amount of interest income is tolerated, but investors should give that share of their dividends to charity (purification).

## Results
- **PASS:** the company passes all five rules.
- **FAIL:** the company breaks at least one rule.
- **REVIEW:** the company is in a borderline industry, or some data is missing, so a person should look closer.

## What the user sees
1. A box to type one or more stock tickers (e.g. AAPL, MSFT, JPM).
2. A "Run screen" button.
3. A results table showing each company with a green, red or yellow result.
4. Click any company to see each rule, its percentage, and whether it passed.
5. A manual tab to type in numbers from a company's annual report, for companies with limited online data (e.g. some UAE companies).
6. A page explaining the rules in simple language.

## Limitations
- Professional Shariah indices use a 3-year average market cap; we use today's, so results can change with the share price.
- Scholars don't fully agree on the exact limits. Some use total assets instead of market cap.
- Industry labels come from Yahoo Finance and can be too broad, so some companies need a manual check.
- Data from Yahoo Finance may be missing or out of date for some companies.
- This is an educational project, not a religious ruling or investment advice.

## Team
- **Yaman:** Product & Build Lead. Builds the app with Claude Code, designs the user experience, manages GitHub and deployment.
- **Mahmoud:** Research & Testing Lead. Researches Shariah screening rules, tests results against real companies, writes documentation.

## Built with
Python, Streamlit, yfinance, GitHub, and Claude Code (AI coding assistant).
