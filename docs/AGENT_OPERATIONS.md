# JARVIS daily operating model

## Two specialist roles
- **JARVIS** coordinates, keeps the business ledger honest and retains final review authority.
- **Expert 1 — Online Intelligence & Opportunity Radar:** scans public search signals, records source links and flags cost/risk terms. Search-result titles are leads, not verified opportunities.
- **Expert 2 — Business, Content & Revenue Execution:** prepares verification steps, offer outlines and draft content. It does not contact people, publish, buy, apply or commit.

## Automation
GitHub Actions is scheduled daily at 07:00 South African time and can also be started manually. It runs tests, scans public Google News RSS results and writes a Markdown/JSON report as a 30-day Actions artifact and job summary. This is a scheduled runner, not a continuously thinking 24/7 agent.

## Optional free-tier AI model
Without a repository Actions secret named GEMINI_API_KEY, the system performs deterministic keyword triage only and labels the report accordingly. To enable model-assisted analysis, the repository owner must create a Gemini API key under a free-tier account (availability, quotas and terms are controlled by Google), then add it in GitHub:
Repository → Settings → Secrets and variables → Actions → New repository secret → Name: GEMINI_API_KEY.
Never put the key in source code, chat, commits, reports or feedback files. The workflow sends only public search-result metadata to the model. If no key is configured or the call fails, it falls back to rule-based triage.

## Daily feedback
Edit feedback/feedback.json to adjust focus, excluded terms, minimum score and operating notes. Commit the change to main; the next scheduled or manually triggered run applies it. Each report records which settings were used.

## Safety and revenue accounting
- Gqeberha customers only.
- No upfront spend; flag fees, loans, deposits, subscriptions and hidden costs.
- A search result is not verified until its original source is checked for eligibility, dates, total costs and contact details.
- Draft only. Human approval is required before customer/supplier contact, publishing, purchases, applications or commitments.
- Record actual collected cash separately from leads, quotes, orders and forecast revenue.
- Target: R30,000 collected cash by 26 December 2026.
- Do not commit customer personal data to this public repository.

## Current limitations
- Google News RSS is a discovery feed, not exhaustive web research.
- No supplier portals, email, social platforms or customer databases are connected.
- The runner does not make sales, send messages or guarantee revenue.
- GitHub Actions schedules can be delayed and are subject to GitHub availability and account limits.
