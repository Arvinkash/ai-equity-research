from pathlib import Path

from src.sec import (
    get_sec_companies,
    find_company,
    get_company_submissions,
    get_target_filings,
    get_filing_url,
    download_filing,
)

from src.parser import html_to_text

from src.research import collect_research

from src.ai import (
    analyze_research_package,
    save_analysis,
)


def main():

    # ========================================================
    # ASK FOR TICKER
    # ========================================================

    ticker = input(
        "Enter a stock ticker: "
    ).strip().upper()

    if not ticker:

        print(
            "Please enter a stock ticker."
        )

        return

    # ========================================================
    # FIND COMPANY
    # ========================================================

    print()
    print(
        "Looking up company..."
    )

    companies = get_sec_companies()

    company = find_company(
        ticker,
        companies,
    )

    if company is None:

        print(
            f"Company not found for ticker: {ticker}"
        )

        return

    company_name = company["title"]

    print(
        f"Company: {company_name}"
    )

    print(
        f"Ticker: {company['ticker']}"
    )

    print(
        f"CIK: {company['cik_str']}"
    )

    # ========================================================
    # GET SEC SUBMISSIONS
    # ========================================================

    print()
    print(
        "Getting SEC filing information..."
    )

    submissions = get_company_submissions(
        company["cik_str"]
    )

    # ========================================================
    # GET TARGET FILINGS
    # ========================================================

    filings = get_target_filings(
        submissions
    )

    if not filings:

        print(
            "Could not find the required SEC filings."
        )

        return

    print()
    print(
        "Selected SEC filings:"
    )

    for filing in filings:

        print(
            f"  - {filing['form']} | "
            f"Filed: {filing['filing_date']} | "
            f"Period: {filing['report_date']}"
        )

    # ========================================================
    # CREATE COMPANY DATA DIRECTORY
    # ========================================================

    company_folder = (
        Path("data")
        / ticker
        / "filings"
    )

    company_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    # ========================================================
    # DOWNLOAD / PROCESS FILINGS
    # ========================================================

    print()
    print(
        "=" * 80
    )
    print(
        "DOWNLOADING SEC FILINGS"
    )
    print(
        "=" * 80
    )

    for filing in filings:

        print()
        print(
            f"Form: {filing['form']}"
        )

        print(
            f"Filed: {filing['filing_date']}"
        )

        print(
            f"Report Date: {filing['report_date']}"
        )

        print(
            f"Document: "
            f"{filing['primary_document']}"
        )

        # ----------------------------------------------------
        # SEC URL
        # ----------------------------------------------------

        url = get_filing_url(
            company["cik_str"],
            filing,
        )

        print(
            f"URL: {url}"
        )

        # ----------------------------------------------------
        # DOWNLOAD HTML
        # ----------------------------------------------------

        html = download_filing(
            url
        )

        html_filename = (
            f"{filing['form']}_"
            f"{filing['filing_date']}_"
            f"{filing['accession_number'].replace('-', '')}"
            f".html"
        )

        html_filepath = (
            company_folder
            / html_filename
        )

        html_filepath.write_text(
            html,
            encoding="utf-8",
        )

        print(
            f"Saved HTML to: "
            f"{html_filepath}"
        )

        # ----------------------------------------------------
        # PARSE HTML
        # ----------------------------------------------------

        cleaned_text = html_to_text(
            html
        )

        # ----------------------------------------------------
        # SAVE CLEAN TEXT
        # ----------------------------------------------------

        text_filename = (
            f"{filing['form']}_"
            f"{filing['filing_date']}_"
            f"{filing['accession_number'].replace('-', '')}"
            f".txt"
        )

        text_filepath = (
            company_folder
            / text_filename
        )

        text_filepath.write_text(
            cleaned_text,
            encoding="utf-8",
        )

        print(
            f"Saved cleaned text to: "
            f"{text_filepath}"
        )

        print(
            f"Cleaned characters: "
            f"{len(cleaned_text):,}"
        )

    # ========================================================
    # COLLECT EXTERNAL RESEARCH
    # ========================================================

    print()
    print(
        "=" * 80
    )
    print(
        "COLLECTING EXTERNAL RESEARCH"
    )
    print(
        "=" * 80
    )

    research_package = collect_research(
        company_name=company_name,
        ticker=ticker,
    )

    # ========================================================
    # AI SYNTHESIS
    # ========================================================

    print()
    print(
        "=" * 80
    )
    print(
        "RUNNING AI INVESTMENT ANALYSIS"
    )
    print(
        "=" * 80
    )
    print()

    analysis = analyze_research_package(
        research_package=research_package,
        company_name=company_name,
        ticker=ticker,
    )

    # ========================================================
    # SAVE FINAL ANALYSIS
    # ========================================================

    analysis_path = save_analysis(
        analysis=analysis,
        ticker=ticker,
    )

    # ========================================================
    # DISPLAY RESULT
    # ========================================================

    print()
    print(
        "=" * 80
    )
    print(
        "INVESTMENT ANALYSIS"
    )
    print(
        "=" * 80
    )
    print()

    print(
        analysis
    )

    print()
    print(
        "=" * 80
    )
    print(
        f"Analysis saved to: {analysis_path}"
    )
    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()