# AI Equity Research

An AI-powered fundamental equity research tool that combines **SEC filings, earnings-call research, market research, and web-based information** into a unified investment research report.

The goal of the project is to move beyond analyzing individual financial documents and instead have AI synthesize multiple sources simultaneously to identify **investment theses, catalysts, risks, and potential market mispricing**.

---

## Overview

Traditional financial research often requires manually reviewing:

* SEC 10-K filings
* SEC 10-Q filings
* Earnings releases
* Earnings calls
* Management commentary
* Industry research
* Analyst commentary
* Financial news
* Competitive developments

This project automates much of that process.

Given a stock ticker, the system:

1. Identifies the company through the SEC.
2. Retrieves recent SEC filings.
3. Downloads and parses filing documents.
4. Searches the web for relevant external research.
5. Collects earnings-call and market information.
6. Combines the research into a unified research package.
7. Uses OpenAI to synthesize the information.
8. Produces a fundamental investment research report.

The system is designed to work with **any publicly traded company available through the SEC**, rather than being hard-coded for a particular stock.

---

## Architecture

```text
                         ┌─────────────────┐
                         │   Stock Ticker  │
                         │    (AAPL/NVDA)  │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │     SEC API     │
                         │ Company + CIK   │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │ Recent Filings  │
                         │ 10-K / 10-Q     │
                         └────────┬────────┘
                                  │
                                  ▼
                         ┌─────────────────┐
                         │    Parser.py    │
                         │ HTML → Text     │
                         └────────┬────────┘
                                  │
                                  │
              ┌───────────────────┴──────────────────┐
              │                                      │
              ▼                                      ▼
     ┌─────────────────┐                    ┌─────────────────┐
     │   SEC Research  │                    │  Web Research   │
     │                 │                    │                 │
     │ Financial data  │                    │ Earnings calls  │
     │ Business data   │                    │ Market research │
     │ Risk factors    │                    │ Industry news   │
     └────────┬────────┘                    │ Analyst views   │
              │                             └────────┬────────┘
              │                                      │
              └──────────────────┬───────────────────┘
                                 ▼
                     ┌────────────────────────┐
                     │    Research Package    │
                     │                        │
                     │ All sources combined   │
                     └────────────┬───────────┘
                                  │
                                  ▼
                     ┌────────────────────────┐
                     │       OpenAI API       │
                     │                        │
                     │ Fundamental synthesis │
                     └────────────┬───────────┘
                                  │
                                  ▼
                     ┌────────────────────────┐
                     │ Investment Research    │
                     │ Report                 │
                     │                        │
                     │ Bull Case              │
                     │ Bear Case              │
                     │ Investment Theses      │
                     │ Risks                  │
                     │ Catalysts              │
                     │ Market Expectations    │
                     └────────────────────────┘
```

---

## Features

### SEC Filing Retrieval

The system uses SEC company data to identify companies and retrieve recent filings.

Supported filings include:

* 10-K
* 10-Q

The SEC filing workflow retrieves:

* Filing date
* Report date
* Accession number
* Primary document
* Filing URL
* Filing contents

---

### HTML Parsing

SEC filings are downloaded in HTML format and converted into readable text.

`parser.py` uses BeautifulSoup to:

* Remove scripts
* Remove styles
* Remove metadata
* Remove embedded objects
* Remove hidden elements
* Extract visible text
* Normalize whitespace
* Remove consecutive duplicate lines

This produces a cleaner document for downstream AI analysis.

---

### Web Research

The research pipeline uses OpenAI's web-search capabilities to gather external information.

The research process prioritizes:

#### Primary Sources

* SEC filings
* Company investor-relations materials
* Earnings releases
* Official earnings-call materials

#### Secondary Sources

* Major financial publications
* Reputable news organizations
* Research publications
* Industry sources

The system searches for information including:

* Recent earnings calls
* Management commentary
* Analyst commentary
* Market expectations
* Industry developments
* Competitors
* Company-specific news
* Catalysts
* Risks

---

## AI Investment Analysis

The final analysis is generated by combining the research sources rather than analyzing each document independently.

The AI is instructed to:

* Analyze all sources together
* Distinguish facts from interpretations
* Avoid inventing information
* Identify disagreements between sources
* Prioritize primary sources for factual claims
* Treat analyst opinions as interpretations rather than facts
* Identify potential market mispricing
* Develop both bullish and bearish arguments

---

## Research Report

The generated report contains:

### 1. Executive Summary

Overview of the company's current situation and the most important developments.

### 2. Business Overview

Analysis of:

* Core businesses
* Products and services
* Geographic exposure
* Revenue drivers
* Business segments
* Competitive position

### 3. Financial Analysis

Analysis of:

* Revenue
* Revenue growth
* Gross margin
* Operating margin
* Net income
* EPS
* Cash flow
* Free cash flow
* Cash
* Debt
* Capital allocation
* Share repurchases
* Dividends

### 4. Segment Analysis

Analysis of individual business segments and their respective growth drivers and risks.

### 5. Management & Earnings Call Analysis

Analysis of:

* Management tone
* Guidance
* Strategic priorities
* Changes in management language
* Investments
* Risks
* Areas of confidence
* Areas of caution

### 6. Industry & Competitive Landscape

Analysis of:

* Industry growth
* Competitors
* Pricing
* Market share
* Technology changes
* Regulation
* Supply chain conditions
* Customer behavior

### 7. Market Expectations

Analysis of:

* Growth expectations
* Earnings expectations
* Margin expectations
* Bull arguments
* Bear arguments
* Valuation concerns
* Upcoming catalysts

### 8. Bull Case

The strongest fundamental argument for the company.

### 9. Bear Case

The strongest fundamental argument against the company.

### 10. Investment Theses

The system develops multiple specific investment theses.

Each thesis includes:

* Thesis
* Evidence
* Counterargument
* Catalyst
* Falsifier
* Time horizon
* Confidence

### 11. What the Market May Be Missing

Potentially underappreciated:

* Growth drivers
* Risks
* Margin changes
* Capital allocation
* Competitive developments
* Industry changes
* Management strategy

### 12. Key Risks

The five most important risks ranked by significance.

### 13. Key Catalysts

The five most important potential catalysts.

### 14. Key Numbers

A concise summary of important financial metrics.

### 15. Final Investment View

A final assessment focused on the underlying investment thesis rather than a simplistic buy/sell recommendation.

---

## Project Structure

```text
ai-equity-research/
│
├── main.py
│
├── src/
│   ├── ai.py
│   ├── parser.py
│   ├── research.py
│   └── sec.py
│
├── data/
│   └── [generated locally]
│
├── .gitignore
│
└── README.md
```

### `main.py`

The main application entry point.

Responsible for coordinating the complete research pipeline.

---

### `src/sec.py`

Handles interaction with SEC data.

Responsibilities include:

* Finding companies
* Retrieving company submissions
* Finding recent filings
* Constructing filing URLs
* Downloading SEC documents

---

### `src/parser.py`

Converts SEC HTML filings into clean text.

---

### `src/research.py`

Handles the external research pipeline.

Responsibilities include:

* Loading local SEC filings
* Conducting web research
* Collecting market and industry information
* Building the unified research package
* Saving research data

---

### `src/ai.py`

Handles OpenAI-powered analysis.

Responsibilities include:

* Creating the OpenAI client
* Combining research sources
* Generating the investment analysis
* Saving the final report

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Arvinkash/ai-equity-research.git
cd ai-equity-research
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install openai requests beautifulsoup4
```

---

## API Key

The project requires an OpenAI API key.

Set the key as the `OPENAI_API_KEY` environment variable.

### Windows PowerShell

```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

Do **not** hard-code your API key into the source code.

Do **not** commit your API key to GitHub.

---

## Running the Project

From the project directory:

```bash
python main.py
```

The program will ask for a ticker:

```text
Enter a stock ticker: NVDA
```

The pipeline will then:

```text
Looking up company...
Getting SEC filing information...
Downloading SEC filings...
Collecting external research...
Building unified research package...
Running AI investment analysis...
```

The final report is saved locally under:

```text
data/<TICKER>/research/investment_analysis.txt
```

For example:

```text
data/NVDA/research/investment_analysis.txt
```

---

## Example Companies

The system is designed to work across publicly traded companies.

Examples:

```text
AAPL
NVDA
MSFT
GOOG
AMZN
META
TSLA
AMD
JPM
V
```

The system does not contain company-specific logic for these stocks.

The ticker determines which company's SEC filings and external research are collected.

---

## Data Sources

The project primarily uses:

* U.S. Securities and Exchange Commission
* Company investor-relations materials
* Earnings releases and earnings calls
* Public financial research
* Major financial publications
* Public market and industry information

The system is designed to give primary sources greater weight when establishing factual claims.

---

## Hallucination Controls

A major design objective is reducing unsupported AI-generated claims.

The AI analysis prompt explicitly instructs the model to:

* Avoid inventing facts
* Avoid inventing financial figures
* Distinguish facts from interpretations
* Identify disagreements between sources
* Prefer primary sources
* Treat analyst opinions as opinions
* State when information is unavailable
* Avoid forcing a contrarian investment conclusion

However, **AI-generated research should never be assumed to be perfectly accurate**.

Financial information and investment conclusions should be independently verified against the original sources.

---

## Limitations

This project is an experimental research tool and is not a substitute for professional investment research or financial advice.

Potential limitations include:

* Web-search coverage can vary.
* Public analyst research may be limited by paywalls.
* AI-generated summaries can contain errors.
* SEC HTML parsing may lose some table formatting.
* Market expectations can change rapidly.
* The system does not guarantee complete coverage of all relevant information.
* Investment theses are analytical outputs, not guaranteed predictions.

Users should verify important financial figures and claims against primary sources.

---

## Future Improvements

Potential future development includes:

* Better financial-table extraction
* Historical financial trend analysis
* Automated valuation models
* DCF analysis
* Comparable-company valuation
* Earnings-estimate tracking
* Analyst estimate aggregation
* Stock-price integration
* Portfolio-level analysis
* Automated thesis tracking
* Thesis performance monitoring
* Source-level citations throughout the final report
* Persistent research databases
* Historical comparison of management commentary
* Automated earnings-call transcript retrieval
* More sophisticated source reliability scoring

---

## Why I Built This

The project was built to explore how AI can be used to improve the fundamental equity research process.

The core idea is that an investment thesis should not be based on a single document.

A strong research process requires connecting:

```text
Financial Statements
        +
Management Commentary
        +
Industry Developments
        +
Competitive Dynamics
        +
Market Expectations
        +
Catalysts / Risks
        ↓
Investment Thesis
```

The project attempts to automate that synthesis while keeping primary financial sources at the center of the analysis.

---

## Disclaimer

This project is for educational and research purposes only.

Nothing generated by this software constitutes financial, investment, legal, or tax advice.

Always independently verify information before making investment decisions.
