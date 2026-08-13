import requests


SEC_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"

HEADERS = {
    "User-Agent": "StockResearchTool arvinkash@gmail.com"
}


def get_sec_companies():
    response = requests.get(
        SEC_TICKERS_URL,
        headers=HEADERS
    )

    response.raise_for_status()

    return response.json()


def find_company(ticker, companies):
    ticker = ticker.upper()

    for company in companies.values():
        if company["ticker"] == ticker:
            return company

    return None


def get_company_submissions(cik):
    cik = str(cik).zfill(10)

    url = f"https://data.sec.gov/submissions/CIK{cik}.json"

    response = requests.get(
        url,
        headers=HEADERS
    )

    response.raise_for_status()

    return response.json()


def get_recent_filings(
    submissions,
    forms=None,
    limit=10
):
    recent = submissions["filings"]["recent"]

    filings = []

    for i in range(len(recent["form"])):

        form = recent["form"][i]

        if forms is None or form in forms:

            filings.append({
                "form": form,
                "filing_date": recent["filingDate"][i],
                "report_date": recent["reportDate"][i],
                "accession_number": recent["accessionNumber"][i],
                "primary_document": recent["primaryDocument"][i],
            })

        if len(filings) >= limit:
            break

    return filings


def get_filing_url(cik, filing):
    cik = str(cik).zfill(10)

    accession = filing["accession_number"]
    accession_no_dashes = accession.replace("-", "")

    return (
        f"https://www.sec.gov/Archives/edgar/data/"
        f"{int(cik)}/"
        f"{accession_no_dashes}/"
        f"{filing['primary_document']}"
    )


def download_filing(url):
    response = requests.get(
        url,
        headers=HEADERS
    )

    response.raise_for_status()

    return response.text

def get_target_filings(submissions):
    """
    Return exactly:
        - the latest 10-K
        - the latest 10-Q
        - the second-latest 10-Q

    Filings are returned in filing-date order, newest first.
    """

    recent = submissions["filings"]["recent"]

    latest_10k = None
    latest_10qs = []

    for i in range(len(recent["form"])):

        form = recent["form"][i]

        filing = {
            "form": form,
            "filing_date": recent["filingDate"][i],
            "report_date": recent["reportDate"][i],
            "accession_number": recent["accessionNumber"][i],
            "primary_document": recent["primaryDocument"][i],
        }

        if form == "10-K" and latest_10k is None:
            latest_10k = filing

        elif form == "10-Q" and len(latest_10qs) < 2:
            latest_10qs.append(filing)

        # Once we have everything we need, stop.
        if latest_10k is not None and len(latest_10qs) == 2:
            break

    filings = []

    if latest_10k is not None:
        filings.append(latest_10k)

    filings.extend(latest_10qs)

    # Newest filing first
    filings.sort(
        key=lambda x: x["filing_date"],
        reverse=True,
    )

    return filings