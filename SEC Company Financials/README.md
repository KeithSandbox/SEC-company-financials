# SEC Company Financials

Python tools that pull annual revenue and net income for US-listed
companies from the SEC's EDGAR data, with revenue-tag fallbacks and
data-quality checks. Built while learning Python as a finance student.

> For learning and illustration only. Not investment, legal or tax advice.
> Always check figures against the company's own 10-K.

## What it does

- Turns a ticker into the SEC's company ID (CIK)
- Downloads the company facts data, politely and with a local cache
- Keeps one full-year value per fiscal year (repeats and quarterly values removed)
- Tries several revenue tags, because companies label revenue differently
- Flags gaps, stale data and odd values
- Checks itself against known figures from filings

## Example output

Latest fiscal years available when I ran it (December 2026):

| Company | Fiscal year end | Revenue ($m) | Net income ($m) | Net margin |
|---|---|---|---|---|
| Apple | 26 Sep 2026 | 478,834 | 132,175 | 27.6% |
| Microsoft | 30 Jun 2026 | 331,839 | 133,749 | 40.3% |
| Tesla | 31 Dec 2025 | 94,827 | 3,794 | 4.0% |

Fiscal year-ends differ, so these are latest-available, not same-period.

## Files

| File | Purpose |
|---|---|
| `sec_client.py` | Polite, cached requests (pause, timeout, error handling) |
| `sec_lookup.py` | Ticker to CIK, filing history |
| `sec_facts.py` | Annual revenue and net income with tag fallbacks |
| `company_data.py` | Quality checks, tag suggestions, batch summary |
| `test_company_data.py` | Checks results against known filing figures |
| `explore_facts.py` | Look inside the raw company facts data |
| `sec_config_example.py` | Template for your own User-Agent |

## Setup

1. Install Python 3.10 or newer.
2. `python -m pip install -r requirements.txt`
3. Copy `sec_config_example.py` to `sec_config.py` and put in **your own
   name and a real email**. The SEC asks automated users to identify
   themselves, and rate-limits heavy use. Never commit `sec_config.py`.
4. Run `python company_data.py` for a batch summary, or
   `python test_company_data.py` to run the checks.

## Being a good citizen

The code pauses between requests and saves everything locally for 24 hours.
Please read the SEC's current guidance on automated access before use.

## Limitations

- US-GAAP data only. Banks, insurers and foreign filers may need extra tags
- Net income uses the `NetIncomeLoss` tag (attributable to the parent)
- Different fiscal year-ends are not aligned
- A company that changes tags or restates may show surprises
- Tested on a handful of companies only

## What I learned

[I learned how to automate Excel processes using Python. One takeaway is that the Excel calculations can also be calculated through code.]

## Next steps

- Align companies by calendar period
- Add balance sheet items
- Build a small Streamlit front end

## About

Built in December 2026 by a finance student in Nairobi.
[https://www.linkedin.com/in/keith-malova-b79515375/]