#!/usr/bin/env python3
"""JARVIS daily runner. Search signals are leads, not verified opportunities."""
from __future__ import annotations
import argparse, datetime as dt, html, json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

TZ = dt.timezone(dt.timedelta(hours=2))
UA = "EverydayFindsZA-JARVIS/0.1"
QUERIES = [
    '"Gqeberha" small business opportunities grant OR funding',
    '"Eastern Cape" free business support training equipment donation',
    '"South Africa" zero upfront cost reseller supplier small business',
    '"Gqeberha" business website social media services small business',
    '"South Africa" free AI tools small business marketing automation',
]
POSITIVE = ("free", "grant", "funding", "donation", "sponsor", "no upfront", "zero cost",
            "small business", "supplier", "reseller", "training", "equipment", "website",
            "marketing", "customer", "tender")
COST_FLAGS = ("application fee", "deposit required", "loan", "repayment", "subscription",
              "monthly fee", "registration fee", "paid course")

def fetch_rss(query: str) -> list[dict[str, str]]:
    params = urllib.parse.urlencode({"q": query, "hl": "en-ZA", "gl": "ZA", "ceid": "ZA:en"})
    req = urllib.request.Request("https://news.google.com/rss/search?" + params, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as response:
        root = ET.fromstring(response.read())
    found = []
    for node in root.findall("./channel/item"):
        title = html.unescape((node.findtext("title") or "").strip())
        link = (node.findtext("link") or "").strip()
        src = node.find("source")
        if title and link:
            found.append({"title": title, "url": link, "published": (node.findtext("pubDate") or "").strip(),
                          "source": ((src.text or "").strip() if src is not None else ""), "query": query})
    return found

def score_item(item: dict[str, str], excluded: list[str]) -> tuple[int, list[str], list[str]]:
    text = (item["title"] + " " + item["query"]).lower()
    if any(term.lower() in text for term in excluded):
        return 0, [], ["Excluded by feedback settings"]
    positives = [w for w in POSITIVE if w in text]
    costs = [w for w in COST_FLAGS if w in text]
    score = min(10, len(positives) * 2 + (2 if "gqeberha" in text or "eastern cape" in text else 0))
    return max(0, score - len(costs) * 2), positives, costs

def load_feedback(path: Path) -> dict[str, Any]:
    defaults = {"business_focus": ["zero-upfront-cost revenue", "Gqeberha customers", "free equipment and grants"],
                "excluded_keywords": [], "minimum_score": 2, "notes": []}
    if not path.exists():
        return defaults
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else defaults
    except (json.JSONDecodeError, OSError):
        defaults["notes"] = ["Feedback file unreadable; safe defaults applied."]
        return defaults

def gemini_review(items: list[dict[str, Any]]) -> str | None:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or not items:
        return None
    prompt = ("You are a cautious analyst for Everyday Finds ZA in Gqeberha, South Africa. Analyse only "
      "the supplied public search-result metadata. Do not invent facts, contacts, prices, eligibility or "
      "source contents. Separate known metadata from unknowns. Prioritise legitimate zero-upfront-cost "
      "routes to collected cash. Exclude loans and paid subscriptions. Return concise Markdown with "
      "strongest signals, risks/unknowns and three verification steps. Do not contact anyone or commit.\n"
      + json.dumps(items[:25], ensure_ascii=False))
    body = json.dumps({"contents":[{"parts":[{"text":prompt}]}],
                       "generationConfig":{"temperature":0.2,"maxOutputTokens":900}}).encode()
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=" + urllib.parse.quote(key)
    req = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json","User-Agent":UA})
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            data = json.loads(response.read())
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as exc:
        print("AI_MODEL_ERROR: " + type(exc).__name__ + ": " + str(exc), file=sys.stderr)
        return None

def build_report(items: list[dict[str, Any]], feedback: dict[str, Any], ai_text: str | None,
                 errors: list[str], now: dt.datetime) -> str:
    threshold = int(feedback.get("minimum_score", 2))
    selected = sorted((x for x in items if x["score"] >= threshold),
                      key=lambda x:(x["score"], x["published"]), reverse=True)
    lines = ["# JARVIS Daily Intelligence & Revenue Brief",
      f"**Generated:** {now.strftime('%Y-%m-%d %H:%M %Z')}  ",
      "**Business:** Everyday Finds ZA — Gqeberha only  ",
      "**Revenue target:** R30,000 collected cash by 26 December 2026  ",
      "**Status:** " + ("AI-assisted review completed" if ai_text else "RULE-BASED TRIAGE ONLY — AI model not connected"),
      "", "## Expert 1 — Online Intelligence & Opportunity Radar",
      f"Search results collected: **{len(items)}**; signals meeting feedback threshold: **{len(selected)}**.",
      "These are unverified search signals until the original source, eligibility, costs, dates and contact route are checked.", ""]
    for n, item in enumerate(selected[:15], 1):
        cost = ", ".join(item["cost_flags"]) if item["cost_flags"] else "No cost flag in title (not proof of zero cost)"
        lines += [f"### {n}. {item['title']}", f"- Score: {item['score']}/10 | Source: {item['source'] or 'Google News RSS'}",
          f"- Published: {item['published'] or 'Not supplied'}",
          f"- Signals: {', '.join(item['positive_signals']) or 'No strong positive signal'}",
          f"- Cost/risk flags: {cost}", f"- Original result: {item['url']}", ""]
    if not selected:
        lines.append("No results met the current threshold. Do not manufacture opportunities.")
    lines += ["## Expert 2 — Business, Content & Revenue Execution",
      "Draft actions only; nothing has been sent or published.",
      "1. Verify the strongest local signals against the original issuer/provider page.",
      "2. Reject routes requiring upfront payment, loans, hidden fees or unapproved commitments.",
      "3. Turn only verified, costed opportunities into tested offers and draft content.",
      "4. Track actual cash received separately from leads, quotes, orders and forecasts.",
      "", "## AI review",
      ai_text or "Not run: GEMINI_API_KEY is absent or the model request failed. This is deterministic triage, not a generative AI assessment.",
      "", "## Daily feedback",
      "- Business focus: " + ", ".join(feedback.get("business_focus", [])),
      "- Excluded keywords: " + (", ".join(feedback.get("excluded_keywords", [])) or "None"),
      f"- Minimum signal score: {threshold}/10",
      "- Notes: " + ("; ".join(feedback.get("notes", [])) or "None"), "", "## Run health"]
    lines += ["- " + e for e in errors] if errors else ["- All configured RSS queries completed."]
    lines += ["- No emails, messages, posts, applications, purchases or supplier commitments were made.",
              "- No revenue is claimed by this report.", ""]
    return "\n".join(lines)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--feedback", default="feedback/feedback.json")
    parser.add_argument("--output-dir", default="reports")
    args = parser.parse_args()
    now = dt.datetime.now(TZ)
    feedback = load_feedback(Path(args.feedback))
    raw, errors = [], []
    for query in QUERIES:
        try: raw.extend(fetch_rss(query))
        except Exception as exc: errors.append(f"RSS query failed: {type(exc).__name__}: {exc}")
    unique = {}
    for item in raw: unique.setdefault(item["url"], item)
    items = []
    for item in unique.values():
        score, positive, costs = score_item(item, feedback.get("excluded_keywords", []))
        items.append({**item, "score":score, "positive_signals":positive, "cost_flags":costs})
    ai_text = gemini_review(items)
    report = build_report(items, feedback, ai_text, errors, now)
    output = Path(args.output_dir); output.mkdir(parents=True, exist_ok=True)
    day = now.strftime("%Y-%m-%d")
    (output / f"{day}.md").write_text(report, encoding="utf-8")
    (output / f"{day}.json").write_text(json.dumps({"generated_at":now.isoformat(),"items":items,
      "ai_assisted":bool(ai_text),"errors":errors}, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as stream: stream.write(report)
    print(f"JARVIS run complete: {len(items)} unique signals; AI-assisted={bool(ai_text)}; errors={len(errors)}")
    return 0 if items or not errors else 1

if __name__ == "__main__":
    raise SystemExit(main())
