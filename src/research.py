from pathlib import Path
from datetime import datetime
import os

from openai import OpenAI


# ============================================================
# CONFIG
# ============================================================

MODEL = "gpt-5.4"

RESEARCH_DIR_NAME = "research"


# ============================================================
# OPENAI CLIENT
# ============================================================

def get_client():
    """
    Create an OpenAI client using the OPENAI_API_KEY
    environment variable.
    """

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not set."
        )

    return OpenAI()


# ============================================================
# EXTRACT DATE FROM FILENAME
# ============================================================

def extract_date(filename):
    """
    Extract a YYYY-MM-DD date from a filing filename.
    """

    parts = filename.split("_")

    for part in parts:

        if len(part) == 10:

            try:

                datetime.strptime(
                    part,
                    "%Y-%m-%d"
                )

                return part

            except ValueError:
                pass

    return "Unknown"


# ============================================================
# LOCAL SEC FILINGS
# ============================================================

def get_local_filings(
    ticker,
):
    """
    Load:

        - the latest 10-K
        - the two latest 10-Q filings

    Returns newest filings first.
    """

    filings_dir = (
        Path("data")
        / ticker
        / "filings"
    )

    if not filings_dir.exists():
        return []

    ten_k_files = []
    ten_q_files = []

    for path in filings_dir.glob("*.txt"):

        name = path.name.upper()

        if name.startswith("10-K_"):

            ten_k_files.append(path)

        elif name.startswith("10-Q_"):

            ten_q_files.append(path)

    # --------------------------------------------------------
    # Sort newest first
    # --------------------------------------------------------

    ten_k_files.sort(
        key=lambda p: extract_date(p.name),
        reverse=True,
    )

    ten_q_files.sort(
        key=lambda p: extract_date(p.name),
        reverse=True,
    )

    selected = []

    # --------------------------------------------------------
    # Latest 10-K
    # --------------------------------------------------------

    if ten_k_files:

        path = ten_k_files[0]

        selected.append(
            {
                "form": "10-K",
                "filing_date": extract_date(
                    path.name
                ),
                "text": path.read_text(
                    encoding="utf-8"
                ),
                "path": str(path),
            }
        )

    # --------------------------------------------------------
    # Two latest 10-Qs
    # --------------------------------------------------------

    for path in ten_q_files[:2]:

        selected.append(
            {
                "form": "10-Q",
                "filing_date": extract_date(
                    path.name
                ),
                "text": path.read_text(
                    encoding="utf-8"
                ),
                "path": str(path),
            }
        )

    # --------------------------------------------------------
    # Sort entire package newest first
    # --------------------------------------------------------

    selected.sort(
        key=lambda x: x["filing_date"],
        reverse=True,
    )

    return selected


# ============================================================
# WEB RESEARCH
# ============================================================

def search_web_research(
    company_name,
    ticker,
):
    """
    Use OpenAI web search to collect external research.

    The output is intended to become a source-grounded
    research package for a separate synthesis step.
    """

    client = get_client()

    prompt = f"""
You are a financial research assistant building a
source-grounded fundamental equity research database.

Company:
{company_name}

Ticker:
{ticker}

Use web search extensively.

Your job is NOT to produce an investment recommendation.

Your job is to collect and organize reliable evidence that
another AI analyst will later use to construct an investment
thesis.

============================================================
SOURCE PRIORITY
============================================================

Prioritize sources in this order:

1. SEC filings
2. Company investor relations pages
3. Company earnings releases
4. Official earnings call materials
5. Official company presentations
6. Reputable financial publications
7. Major news organizations
8. Reputable industry publications
9. Publicly available analyst / sell-side research

Avoid relying on:

- anonymous posts
- forums
- social media
- low-quality financial blogs
- unsourced claims
- search-result snippets without a reliable underlying source

============================================================
MOST RECENT EARNINGS CALLS
============================================================

Find the TWO most recent earnings calls or earnings
transcripts.

For each one identify:

- quarter
- date
- source
- URL
- revenue commentary
- margin commentary
- guidance
- management priorities
- major risks
- important catalysts
- notable changes from the previous call

Prioritize the company's own earnings materials when available.

============================================================
COMPANY DEVELOPMENTS
============================================================

Find important recent developments involving the company.

Include:

- major product developments
- acquisitions
- divestitures
- restructuring
- management changes
- strategic investments
- regulatory developments
- major customer developments
- supply-chain developments
- competitive developments

============================================================
MARKET / SELL-SIDE RESEARCH
============================================================

Find publicly available analyst and sell-side research.

For each useful source identify:

- analyst or institution
- date
- source
- URL
- bullish argument
- bearish argument
- earnings expectations if explicitly stated
- valuation arguments if explicitly stated
- catalysts
- risks

IMPORTANT:

Do not turn analyst opinions into facts.

Explicitly label them as analyst or market expectations.

============================================================
INDUSTRY RESEARCH
============================================================

Find useful recent information about the company's industry.

Focus on:

- industry growth
- demand trends
- pricing
- market share
- technology changes
- regulation
- supply chains
- customer behavior
- competitive dynamics

============================================================
COMPETITORS
============================================================

Identify important developments involving major competitors.

Explain why each development may matter to the company.

============================================================
CATALYSTS
============================================================

Identify important potential catalysts.

For each:

- event
- expected timing if available
- evidence
- why it matters

============================================================
RISKS
============================================================

Identify important risks.

For each:

- risk
- evidence
- probability if supported by a source
- potential impact
- what investors should monitor

============================================================
SOURCE-GROUNDING REQUIREMENTS
============================================================

This is extremely important.

Every substantive factual claim must be traceable to a
specific source found through web search or the provided
research material.

For each important source provide:

SOURCE:
TITLE:
DATE:
URL:
TYPE:
KEY FACTS:
WHY IT MATTERS:

Never fabricate:

- URLs
- publication dates
- analyst names
- earnings numbers
- guidance
- valuation targets
- market-share figures
- quotations

If you cannot verify something from a reliable source,
do not state it as fact.

If a source expresses an opinion, clearly label it as an
opinion.

If sources disagree, report the disagreement rather than
choosing one without explanation.

============================================================
OUTPUT
============================================================

Return a structured research package.

Do NOT write the final investment thesis.

The next AI stage will synthesize the research.
"""

    response = client.responses.create(
        model=MODEL,
        tools=[
            {
                "type": "web_search"
            }
        ],
        input=prompt,
    )

    return response.output_text


# ============================================================
# BUILD RESEARCH PACKAGE
# ============================================================

def build_research_package(
    company_name,
    ticker,
    filings,
    web_research,
):
    """
    Combine SEC filings and external research into one
    unified research package.
    """

    sections = []

    sections.append(
        "=" * 80
    )

    sections.append(
        f"FUNDAMENTAL RESEARCH PACKAGE: "
        f"{company_name} ({ticker})"
    )

    sections.append(
        "=" * 80
    )

    sections.append("")

    # --------------------------------------------------------
    # SEC FILINGS
    # --------------------------------------------------------

    sections.append(
        "================ SEC FILINGS ================"
    )

    sections.append("")

    if filings:

        for filing in filings:

            sections.append(
                "--------------------------------------------------"
            )

            sections.append(
                f"FORM: {filing['form']}"
            )

            sections.append(
                f"FILING DATE: {filing['filing_date']}"
            )

            sections.append(
                f"SOURCE FILE: {filing['path']}"
            )

            sections.append(
                "--------------------------------------------------"
            )

            sections.append(
                filing["text"]
            )

            sections.append("")

    else:

        sections.append(
            "No local SEC filings were found."
        )

    # --------------------------------------------------------
    # WEB RESEARCH
    # --------------------------------------------------------

    sections.append(
        "================ WEB / MARKET RESEARCH ================"
    )

    sections.append("")

    sections.append(
        web_research
    )

    sections.append("")

    # --------------------------------------------------------
    # RETURN
    # --------------------------------------------------------

    return "\n".join(
        sections
    )


# ============================================================
# SAVE RESEARCH PACKAGE
# ============================================================

def save_research_package(
    package,
    ticker,
):
    """
    Save the complete research package.
    """

    research_dir = (
        Path("data")
        / ticker
        / RESEARCH_DIR_NAME
    )

    research_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        research_dir
        / "research_package.txt"
    )

    output_path.write_text(
        package,
        encoding="utf-8",
    )

    return output_path


# ============================================================
# MAIN RESEARCH COLLECTION FUNCTION
# ============================================================

def collect_research(
    company_name,
    ticker,
):
    """
    Main research collection pipeline.

    1. Load latest 10-K.
    2. Load two latest 10-Qs.
    3. Search the web.
    4. Combine all research.
    5. Save the package.
    """

    print()
    print(
        "=" * 80
    )
    print(
        "COLLECTING FUNDAMENTAL RESEARCH"
    )
    print(
        "=" * 80
    )
    print()

    # --------------------------------------------------------
    # SEC FILINGS
    # --------------------------------------------------------

    print(
        "Loading SEC filings..."
    )

    filings = get_local_filings(
        ticker=ticker,
    )

    print(
        f"Found {len(filings)} target filing(s)."
    )

    for filing in filings:

        print(
            f"  - {filing['form']} "
            f"({filing['filing_date']})"
        )

    # --------------------------------------------------------
    # WEB RESEARCH
    # --------------------------------------------------------

    print()
    print(
        "Searching the web for:"
    )

    print(
        "  - Two most recent earnings calls"
    )

    print(
        "  - Management commentary"
    )

    print(
        "  - Analyst / sell-side research"
    )

    print(
        "  - Industry developments"
    )

    print(
        "  - Competitors"
    )

    print(
        "  - Catalysts"
    )

    print(
        "  - Risks"
    )

    print()

    web_research = search_web_research(
        company_name=company_name,
        ticker=ticker,
    )

    # --------------------------------------------------------
    # BUILD PACKAGE
    # --------------------------------------------------------

    print()
    print(
        "Building unified research package..."
    )

    package = build_research_package(
        company_name=company_name,
        ticker=ticker,
        filings=filings,
        web_research=web_research,
    )

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    output_path = save_research_package(
        package=package,
        ticker=ticker,
    )

    print(
        f"Saved research package to: "
        f"{output_path}"
    )

    print(
        f"Research package size: "
        f"{len(package):,} characters"
    )

    return package