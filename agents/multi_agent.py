#!/usr/bin/env python3
"""JARVIS five-workstream runner. Search signals are leads, never verified opportunities."""
from __future__ import annotations
import argparse, datetime as dt, json, os
from pathlib import Path
from typing import Any
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from jarvis_daily import TZ, fetch_rss, score_item, load_feedback, gemini_review

AGENTS: list[dict[str, Any]] = [
 {"id":"business_opportunity_hunter","name":"Business & Customer Opportunity Hunter","mission":"Find Gqeberha customers with real needs and a zero-upfront route to a paid service.","queries":[
  '"Gqeberha" small business needs website OR social media OR digital marketing',
  '"Gqeberha" business request quote website design OR printing OR content services',
  '"Nelson Mandela Bay" small business supplier opportunity RFQ services']},
 {"id":"free_support_scout","name":"Free Promotions & Technology Try-outs","mission":"Find genuinely free support, gifted equipment, samples, sponsorships and pro-bono help; reject hidden costs.","queries":[
  '"South Africa" free small business equipment donation sponsorship no application fee',
  '"Eastern Cape" free business support mentorship training equipment small business',
  '"South Africa" free technology pilot product testing small business no deposit']},
 {"id":"trading_research","name":"Trading Expert — Research & Paper Trading Only","mission":"Research free market-learning and paper-trading tools separately from business cash; never place trades.","queries":[
  '"South Africa" free paper trading platform backtesting tools',
  '"open source" trading journal backtesting platform free',
  '"TradingView" paper trading risk management education free']},
 {"id":"tender_scout","name":"JARVIS Tender & RFQ Scout","mission":"Find official open tenders/RFQs and assess eligibility, deadlines, costs and delivery capacity.","queries":[
  'site:etenders.gov.za Gqeberha RFQ website digital services printing',
  'site:etenders.gov.za Eastern Cape RFQ small supplier services',
  '"Nelson Mandela Bay Municipality" tender RFQ supplier 2026',
  '"Eastern Cape Provincial Treasury" tender bulletin RFQ']},
 {"id":"market_quality_review","name":"JARVIS Market & Quality Review","mission":"Watch customer demand, competitors, emerging needs and free tools; identify a measurable improvement.","queries":[
  '"Gqeberha" small business customer demand services 2026',
  '"South Africa" small business digital marketing trends customer demand 2026',
  '"South Africa" free open source AI business tools release']}
]

def run_agent(agent: dict[str, Any], feedback: dict[str, Any]) -> dict[str, Any]:
    found, errors = [], []
    for query in agent["queries"]:
        try: found.extend(fetch_rss(query))
        except Exception as exc: errors.append(f"{query}: {type(exc).__name__}: {exc}")
    unique = {}
    for item in found: unique.setdefault(item["url"], item)
    assessed = []
    for item in unique.values():
        score, positives, costs = score_item(item, feedback.get("excluded_keywords", []))
        assessed.append({**item,"score":score,"positive_signals":positives,"cost_flags":costs,
                         "verification_status":"UNVERIFIED_SEARCH_SIGNAL"})
    threshold = int(feedback.get("minimum_score", 2))
    ranked = sorted((x for x in assessed if x["score"] >= threshold),
                    key=lambda x:(x["score"],x["published"]), reverse=True)
    return {"agent_id":agent["id"],"agent_name":agent["name"],"mission":agent["mission"],
            "queries_run":len(agent["queries"]),"signals_collected":len(assessed),
            "signals_above_threshold":len(ranked),
            "status":"SIGNALS_FOUND" if ranked else ("NO_QUALIFYING_SIGNALS" if not errors else "FEED_ERRORS"),
            "errors":errors,"signals":ranked[:10]}

def build_report(results: list[dict[str, Any]], ai_review: str | None, now: dt.datetime) -> str:
    total=sum(x["signals_collected"] for x in results)
    qualified=sum(x["signals_above_threshold"] for x in results)
    lines=["# JARVIS Multi-Agent Business Intelligence",
      f"**Generated:** {now.strftime('%Y-%m-%d %H:%M %Z')}",
      "**Business:** Everyday Finds ZA — Gqeberha only",
      "**Mission:** R30,000 actual collected cash by 26 December 2026; no upfront spending.",
      "**Engine:** Deterministic multi-workstream discovery; optional model review only if configured.",
      f"**Workstreams:** {len(results)} | **Signals:** {total} | **Above threshold:** {qualified}","",
      "> Search results are unverified leads, not verified opportunities. Check original sources, eligibility, full costs, deadlines and capacity before any GO decision. No outreach, purchases, applications, posts or trades are made.","",
      "## JARVIS coordinator verdict",
      "Prioritise the shortest legitimate route to a paying Gqeberha customer. Reject unapproved upfront spending. Keep business revenue separate from paper-trading research. Actual collected cash is NOT VERIFIED by this discovery run.",""]
    for result in results:
        lines += [f"## {result['agent_name']}",
          f"**Status:** {result['status']} | Queries: {result['queries_run']} | Signals: {result['signals_collected']} | Above threshold: {result['signals_above_threshold']}",
          result["mission"],""]
        for n,item in enumerate(result["signals"],1):
            costs=", ".join(item["cost_flags"]) if item["cost_flags"] else "No cost flag in title; not proof of free"
            lines += [f"### {n}. {item['title']}",f"- Source: {item['source'] or 'Google News RSS'}",
              f"- Published: {item['published'] or 'Not supplied'}",f"- Triage score: {item['score']}/10",
              f"- Cost/risk flags: {costs}",f"- Verification: {item['verification_status']}",
              f"- Link: {item['url']}",""]
        if not result["signals"]: lines += ["No qualifying search signals returned for this workstream.",""]
        if result["errors"]: lines += ["**Feed errors:**"]+[f"- {e}" for e in result["errors"]]+[""]
    lines += ["## Optional model review",
      ai_review or "NOT CONNECTED / NOT RUN. No generative model reasoning is claimed. Base discovery and triage ran without a paid API.","",
      "## Execution boundaries","- No emails or messages sent; no customers or suppliers contacted.",
      "- No content published; no tenders or grants submitted.","- No purchases, subscriptions or live trades.",
      "- No revenue or bank receipt claimed.","- GitHub Actions is scheduled, not a 24/7 continuously thinking agent.",""]
    return "\n".join(lines)

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--feedback",default="feedback/feedback.json")
    parser.add_argument("--output-dir",default="reports")
    args=parser.parse_args()
    feedback=load_feedback(Path(args.feedback))
    now=dt.datetime.now(TZ)
    results=[run_agent(agent,feedback) for agent in AGENTS]
    flattened=[signal for result in results for signal in result["signals"]]
    ai_review=gemini_review(flattened) if os.getenv("GEMINI_API_KEY","").strip() else None
    report=build_report(results,ai_review,now)
    output=Path(args.output_dir); output.mkdir(parents=True,exist_ok=True)
    day=now.strftime("%Y-%m-%d")
    payload={"generated_at":now.isoformat(),"engine":"deterministic_multi_workstream_v1",
      "llm_review_enabled":bool(ai_review),"workstreams":results,
      "revenue":{"actual_collected_cash_zar":None,"status":"NOT_VERIFIED"}}
    (output/f"{day}.md").write_text(report,encoding="utf-8")
    (output/f"{day}.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    summary=os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary,"a",encoding="utf-8") as stream: stream.write(report)
    errors=sum(len(x["errors"]) for x in results)
    print(f"JARVIS run complete: {len(results)} workstreams; {sum(x['signals_collected'] for x in results)} signals; optional LLM={bool(ai_review)}; feed errors={errors}")
    return 0 if any(x["signals_collected"] for x in results) or not errors else 1

if __name__ == "__main__": raise SystemExit(main())
