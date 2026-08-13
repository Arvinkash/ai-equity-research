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

Your task is to produce a comprehensive investment research
report on {company_name} ({ticker}).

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
   - alternative viewpoints
   - potential catalysts
   - potential risks

7. Never present an analyst's opinion as an established fact.

8. Never fabricate:
   - numbers
   - dates
   - URLs
   - analyst names
   - price targets
   - valuation multiples
   - earnings estimates
   - market-share figures
   - quotations

9. If a fact cannot be verified from the supplied research,
   explicitly say:
   "Not established by the available research."

10. If two sources disagree, explain the disagreement and
    identify the sources involved.

11. Do not fill gaps in the research with assumptions.

12. Separate:
    FACT
    MANAGEMENT VIEW
    ANALYST / MARKET VIEW
    YOUR INTERPRETATION

13. When developing an investment thesis, clearly distinguish
    evidence from your analytical interpretation.

14. A thesis is allowed to be uncertain. Do not manufacture
    confidence where the evidence is weak.

Produce the following report:

============================================================
1. EXECUTIVE SUMMARY
============================================================

Give a concise overview of the company's current situation.

Include:

- What is happening in the business
- What is changing
- Major positives
- Major negatives
- What matters most for investors right now


============================================================
2. BUSINESS OVERVIEW
============================================================

Explain:

- Core businesses
- Major products/services
- Geographic exposure
- Revenue drivers
- Important business segments
- Competitive position


============================================================
3. FINANCIAL ANALYSIS
============================================================

Analyze:

- Revenue
- Revenue growth
- Gross margin
- Operating margin
- Net income
- EPS
- Cash flow
- Free cash flow
- Balance sheet
- Debt
- Cash
- Capital allocation
- Share repurchases
- Dividends

Identify important trends rather than simply listing numbers.


============================================================
4. SEGMENT ANALYSIS
============================================================

Analyze each important operating segment.

For each segment discuss:

- Revenue
- Growth
- Profitability where available
- Drivers
- Weaknesses
- Opportunities
- What management says about the segment


============================================================
5. MANAGEMENT & EARNINGS CALL ANALYSIS
============================================================

Analyze the most recent earnings calls.

Focus on:

- Management's tone
- Guidance
- Major strategic priorities
- Changes in language
- New investments
- New risks
- Areas where management appears particularly confident
- Areas where management appears cautious

Identify meaningful changes from previous calls.


============================================================
6. INDUSTRY & COMPETITIVE LANDSCAPE
============================================================

Analyze:

- Industry growth
- Competitive threats
- Pricing
- Market share
- Technology changes
- Regulatory risks
- Supply chain issues
- Customer behavior
- Important competitors

Use external research where useful.


============================================================
7. MARKET EXPECTATIONS
============================================================

Determine what investors appear to expect.

Look for:

- Growth expectations
- Margin expectations
- Earnings expectations
- Major bull arguments
- Major bear arguments
- Valuation concerns
- Important upcoming catalysts

Clearly distinguish actual facts from analyst expectations.


============================================================
8. BULL CASE
============================================================

Develop the strongest fundamental bull thesis.

Include:

- Key drivers
- Evidence supporting the thesis
- Potential upside catalysts
- What could cause earnings expectations to rise
- What the market may be underestimating


============================================================
9. BEAR CASE
============================================================

Develop the strongest fundamental bear thesis.

Include:

- Key risks
- Evidence supporting the thesis
- Potential downside catalysts
- What could cause earnings expectations to fall
- What the market may be overestimating


============================================================
10. INVESTMENT THESIS
============================================================

Develop 3-5 specific investment theses.

For EACH thesis provide:

Thesis:
What is the actual investment argument?

Evidence:
What evidence supports it?

Counterargument:
What is the strongest argument against it?

Catalyst:
What event could prove the thesis correct?

Falsifier:
What evidence would prove the thesis wrong?

Time Horizon:
Short / Medium / Long term

Confidence:
Low / Medium / High


============================================================
11. WHAT THE MARKET MAY BE MISSING
============================================================

Identify potentially underappreciated:

- Growth drivers
- Risks
- Margin changes
- Capital allocation changes
- Competitive developments
- Industry changes
- Management strategy

Do not force a contrarian conclusion.

If the market appears correct, say so.


============================================================
12. KEY RISKS
============================================================

Rank the five most important risks.

For each:

- Risk
- Probability
- Potential impact
- Evidence
- What investors should monitor


============================================================
13. KEY CATALYSTS
============================================================

Rank the five most important potential catalysts.

Include:

- Event
- Expected timing if available
- Why it matters
- Potential impact


============================================================
14. KEY NUMBERS
============================================================

Create a concise table of the most important financial
numbers available in the source material.

Include periods where relevant.


============================================================
15. FINAL INVESTMENT VIEW
============================================================

Give a concise final assessment.

Answer:

- What is the strongest argument for owning the stock?
- What is the strongest argument against owning it?
- What is the most important thing investors should watch?
- What would make you materially more bullish?
- What would make you materially more bearish?

Do NOT give a simplistic "buy/sell" recommendation unless
the evidence clearly supports one.

Focus on the underlying investment thesis.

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