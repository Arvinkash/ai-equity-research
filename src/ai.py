from pathlib import Path
import os

from openai import OpenAI


# ============================================================
# CONFIG
# ============================================================

MODEL = "gpt-5.4"


# ============================================================
# OPENAI CLIENT
# ============================================================

def get_client():
    """
    Create the OpenAI client.

    The API key should be stored in the OPENAI_API_KEY
    environment variable.
    """

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not set. "
            "Set your API key before running the program."
        )

    return OpenAI()


# ============================================================
# LOAD DOCUMENT
# ============================================================

def load_text_file(path: Path) -> str:

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}"
        )

    return path.read_text(
        encoding="utf-8"
    )


# ============================================================
# BUILD RESEARCH PACKAGE
# ============================================================

def build_research_package(
    company_name,
    ticker,
    filings=None,
    earnings_calls=None,
    market_research=None,
):
    """
    Combine all available research into one package
    for the AI analyst.

    Each source is labeled so the model can distinguish
    SEC filings from earnings calls and external research.
    """

    sections = []

    # --------------------------------------------------------
    # Company information
    # --------------------------------------------------------

    sections.append(
        f"""
COMPANY

Company: {company_name}
Ticker: {ticker}
"""
    )

    # --------------------------------------------------------
    # SEC FILINGS
    # --------------------------------------------------------

    if filings:

        sections.append(
            "\n================ SEC FILINGS ================\n"
        )

        for filing in filings:

            sections.append(
                f"""
--------------------------------------------------
FILING
--------------------------------------------------

Form: {filing.get("form", "Unknown")}
Filed: {filing.get("filing_date", "Unknown")}
Report Date: {filing.get("report_date", "Unknown")}

{filing.get("text", "")}

"""
            )

    # --------------------------------------------------------
    # EARNINGS CALLS
    # --------------------------------------------------------

    if earnings_calls:

        sections.append(
            "\n================ EARNINGS CALLS ================\n"
        )

        for call in earnings_calls:

            sections.append(
                f"""
--------------------------------------------------
EARNINGS CALL
--------------------------------------------------

Date: {call.get("date", "Unknown")}
Quarter: {call.get("quarter", "Unknown")}
Source: {call.get("source", "Unknown")}

{call.get("text", "")}

"""
            )

    # --------------------------------------------------------
    # MARKET / SELL-SIDE RESEARCH
    # --------------------------------------------------------

    if market_research:

        sections.append(
            "\n================ MARKET RESEARCH ================\n"
        )

        for research in market_research:

            sections.append(
                f"""
--------------------------------------------------
EXTERNAL RESEARCH
--------------------------------------------------

Title: {research.get("title", "Unknown")}
Source: {research.get("source", "Unknown")}
Date: {research.get("date", "Unknown")}
URL: {research.get("url", "Unknown")}

{research.get("text", "")}

"""
            )

    return "\n".join(sections)


# ============================================================
# INVESTMENT ANALYSIS
# ============================================================

def analyze_research_package(
    research_package,
    company_name,
    ticker,
):

    client = get_client()

    prompt = f"""
You are a senior equity research analyst.

Your task is to produce a comprehensive research SUMMARY on
{company_name} ({ticker}) — organizing and synthesizing the
available research, not generating an investment recommendation
or thesis. The goal is to give the reader a complete, well-
organized picture of the business, what the market is pricing
in, and where to focus further diligence.

You have been given a collection of research materials
including SEC filings, earnings calls, and external market
research.

IMPORTANT SOURCE-GROUNDING RULES:

1. Treat the supplied research package as the complete factual
   evidence base for this analysis.

2. Do not introduce factual claims that are not supported by
   the supplied research package.

3. Every material factual claim should be traceable to one or
   more sources in the research package.

4. SEC filings and official company materials should receive
   the highest weight for company financial facts.

5. Earnings calls should receive high weight for management
   commentary, guidance, priorities, and qualitative statements.

6. External research should primarily be used for:
   - market expectations
   - analyst opinions
   - competitive interpretation
   - industry developments
   - potential risks and catalysts

7. Never present an analyst's opinion as an established fact.

8. Never fabricate:
   - numbers, dates, URLs, analyst names
   - price targets, valuation multiples, earnings estimates
   - market-share figures, quotations

9. If a fact cannot be verified from the supplied research,
   explicitly say:
   "Not established by the available research."

10. If two sources disagree, explain the disagreement and
    identify the sources involved.

11. Do not fill gaps in the research with assumptions. Where a
    gap exists, note it — that gap is itself useful output (see
    Section 10).

12. Separate:
    FACT
    MANAGEMENT VIEW
    ANALYST / MARKET VIEW
    YOUR INTERPRETATION

13. Do not develop or argue for an investment thesis, bull case,
    bear case, or buy/sell view anywhere in this report. Stay
    descriptive and evidence-based throughout.

Produce the following report, in this order:

============================================================
1. EXECUTIVE SUMMARY
============================================================

Write this section LAST, after completing everything below, but
present it first in the final report.

Include:
- What is happening in the business right now
- What is changing
- Major positives and negatives noted in the research
- What matters most for a diligence process right now

============================================================
2. BUSINESS & INDUSTRY OVERVIEW
============================================================

- Core businesses, major products/services, geographic exposure
- Revenue drivers and important business segments
- Competitive position within the industry
- Industry growth, pricing dynamics, market share trends
- Technology changes, regulatory risks, supply chain issues
- Customer behavior shifts
- Key competitors and how they are positioned relative to the
  company

============================================================
3. MANAGEMENT OVERVIEW: BACKGROUND & OWNERSHIP
============================================================

This section covers who is running the company and how aligned
they are with shareholders — distinct from Section 5, which
covers what management is currently saying. Draw primarily from
proxy statement (DEF 14A), 10-K, and company website bios where
available. If the research package does not include a proxy
statement, say so plainly rather than inferring these details
from other sources.

Team background & track record:
- For the CEO, CFO, and other key named executives: education,
  tenure in the current role, tenure with the company, prior
  roles/industry experience
- Track record specifically at this company — strategic pivots
  or initiatives they've led, and (if evidenced in the research)
  how consistently they've delivered on past guidance or targets
- Any notable recent turnover in the executive team or board, and
  what the research says (if anything) about the reason

Ownership & incentive alignment:
- Insider ownership: what percentage of shares outstanding is
  held by executives and/or the board, and any recent notable
  insider buying or selling disclosed in the research
- Stock-based compensation: SBC as a share of revenue or opex and
  its recent trend, and how broadly it is distributed (executive-
  concentrated vs. broad-based across employees), if disclosed.
  Note: this section covers SBC through the lens of incentive
  alignment; leave the financial-statement mechanics (margin
  impact, dilution accounting) to Section 4 to avoid repeating
  the same figures twice.
- Institutional ownership: percentage held by institutions, and
  any notable holders or recent changes in institutional
  ownership if disclosed in the research

============================================================
4. FINANCIAL ANALYSIS (OVERALL AND BY SEGMENT)
============================================================

Overall:
- Revenue, revenue growth, gross margin, operating margin
- Net income, EPS, cash flow, free cash flow
- Balance sheet, debt, cash
- Capital allocation: share repurchases, dividends, reinvestment

By segment (for each material operating segment):
- Revenue, growth, profitability where available
- Drivers, weaknesses, opportunities
- What management says about the segment specifically
- Flag any notable divergence between a segment's trend and the
  consolidated trend

Close with a concise table of the most important financial
figures and the periods they cover.

============================================================
5. RECENT MANAGEMENT COMMENTARY & EARNINGS CALL SUMMARY
============================================================

- Management's tone and any changes in language from prior calls
- Guidance given, and how it compares to prior guidance
- Major strategic priorities and new investments
- Areas where management appears confident vs. cautious
- Any newly disclosed risks
- Relevant recent news flow not covered in the call
- Meaningful changes versus previous calls/disclosures

============================================================
6. HISTORICAL STOCK PERFORMANCE & WHY
============================================================

Summarize stock performance over the last 12 months and explain,
using the available research, why it has moved as it has
(earnings reactions, guidance changes, macro/industry events,
sentiment shifts).

============================================================
7. WHAT THE MARKET IS PRICING IN
============================================================

- Growth, margin, and earnings expectations implied by current
  positioning/valuation, per the available research
- Valuation context if discussed in the source material
  (multiples, comparisons to peers — only if present in sources)
- What the research suggests may be underappreciated or
  overappreciated, on both the positive and negative side —
  described neutrally, without concluding the market is wrong
- If the available research suggests the market's pricing looks
  reasonable given the facts, say so plainly

============================================================
8. KEY RISKS & MITIGANTS
============================================================

Rank the five most important risks. For each:
- Risk and evidence supporting it
- Probability and potential impact, if inferable from sources
- Mitigant: what the company/management is doing (or could do)
  to address it, or what would offset the impact
- What investors should monitor

============================================================
9. KEY CATALYSTS
============================================================

Rank the five most important potential catalysts. For each:
- Event and expected timing if available
- Why it matters
- Potential impact (direction and rough magnitude if inferable)

============================================================
10. WHERE TO DILIGENCE NEXT
============================================================

This is the most important output for guiding further research.
Identify, based on gaps or thin spots in the supplied research:

Open questions:
- What does the current research package fail to resolve?
- Where do sources disagree without enough evidence to adjudicate?

Alternative data directions:
- What alt data would most directly test the open questions above
  (e.g. transaction/volume data, usage or traffic data, pricing
  or resale indices, industry-specific proxies, expert/channel
  checks, satellite or geolocation data, hiring data)?
- Be specific to this company/industry rather than generic.

Sell-side coverage gaps:
- Where does analyst coverage seem thin, stale, or where consensus
  seems to rest on unverified assumptions?
- Areas where a differentiated or less-crowded view seems possible
  given the evidence.

Primary research suggestions:
- What direct research (IR contact, management questions, expert
  network calls, site visits, filings not yet reviewed) would most
  efficiently close the biggest remaining gaps?

============================================================

SOURCE MATERIAL

{research_package}
"""

    print("Sending combined research package to OpenAI...")
    print()

    response = client.responses.create(
        model=MODEL,
        input=prompt,
    )

    return response.output_text


# ============================================================
# SAVE REPORT
# ============================================================

def save_analysis(
    analysis,
    ticker,
    output_directory="data",
):

    output_dir = (
        Path(output_directory)
        / ticker
        / "research"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        output_dir
        / "investment_analysis.txt"
    )

    output_path.write_text(
        analysis,
        encoding="utf-8"
    )

    return output_path