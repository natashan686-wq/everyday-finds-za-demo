# JARVIS free multi-workstream engine

The scheduled Python runner executes five distinct workstreams: Business & Customer Opportunity Hunter; Free Promotions & Technology Try-outs; Trading Expert (research/paper trading only); Tender & RFQ Scout; and Market & Quality Review. JARVIS coordinates priorities and evidence.

Each workstream uses its own public Google News RSS query set, deduplicates links, applies transparent keyword triage and writes a separate section to a dated Markdown/JSON report.

## Free operating model
- The base discovery and triage run requires no paid API.
- GitHub Actions is subject to free account limits and service availability; compute is not unlimited.
- Optional Gemini model review requires a separately configured API key; provider quotas and terms can change.
- The base engine is deterministic automation, not a generative LLM. Reports state this.
- Search signals are unverified until original sources, eligibility, deadlines, full costs and capacity are checked.
- Scheduled execution is not a 24/7 always-on agent.

## Safety
- Customers: Gqeberha only.
- No upfront spend, paid trials, loans disguised as grants, or refundable-deposit traps.
- Trading research is separate from business cash; no live trades or account funding.
- No outreach, publishing, purchases, applications or commitments without explicit approval.
- Actual collected cash is reported only with evidence; search results never count as revenue.

Reports are saved as dated Markdown/JSON files and attached to the workflow run. The runner does not connect to email, supplier inventory, banking, CRM or social accounts.