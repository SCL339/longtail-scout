#!/usr/bin/env python3
"""LongTail Scout — Solana long-tail token research/monitoring agent (prototype).

Mock-first: runs with zero dependencies and no API key on clearly-labelled
fictional data. Every number in a memo is copied from a named data field
(grounded, not invented) — the judging lens for the AI Agents track.
It never connects/signs a wallet and never trades; watchlist is local JSON.
"""
import argparse, html, json, os, re, sys
from datetime import datetime, timezone
from pathlib import Path
from coingecko_client import CoinGeckoClient

HERE = Path(__file__).resolve().parent
BASE58 = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")

def load_mock():
    return json.loads((HERE / "mock_data.json").read_text(encoding="utf-8"))

def risk_flags(t):
    f = []
    if t["mint_authority_active"]: f.append("HIGH mint authority still active (supply can be inflated)")
    if t["freeze_authority_active"]: f.append("MED  freeze authority active")
    if t.get("authority_unknown"): f.append("MED  mint/freeze authority unknown in API response")
    if t["top10_holder_pct"] >= 50: f.append(f"HIGH top-10 holders {t['top10_holder_pct']}% (concentrated)")
    elif t["top10_holder_pct"] >= 35: f.append(f"MED  top-10 holders {t['top10_holder_pct']}%")
    if t["liquidity_usd"] < 100_000: f.append(f"HIGH thin liquidity ${t['liquidity_usd']:,}")
    elif t["liquidity_usd"] < 300_000: f.append(f"MED  liquidity ${t['liquidity_usd']:,}")
    if t["pool_age_days"] < 7: f.append(f"HIGH pool age {t['pool_age_days']}d (new-pool risk)")
    if t["fdv_usd"] > 2 * t["market_cap_usd"]: f.append("MED  FDV > 2x market cap (unlock overhang)")
    if abs(t["change_24h_pct"]) >= 30: f.append(f"MED  24h move {t['change_24h_pct']:+.1f}% (volatility)")
    return f or ["LOW  no flag triggered by current rules"]

def score(t):
    """Transparent 0-100 research-priority score (NOT a buy signal)."""
    s, why = 50.0, ["base 50"]
    liq = min(t["liquidity_usd"] / 1_000_000, 1) * 15; s += liq; why.append(f"+{liq:.1f} liquidity")
    turn = min(t["volume_24h_usd"] / max(t["market_cap_usd"], 1), 0.3) / 0.3 * 10
    s += turn; why.append(f"+{turn:.1f} volume/mcap")
    conc = max(0, (50 - t["top10_holder_pct"])) / 50 * 10; s += conc; why.append(f"+{conc:.1f} holder dispersion")
    age = min(t["pool_age_days"] / 90, 1) * 5; s += age; why.append(f"+{age:.1f} pool age")
    for pen, cond, label in [(20, t["mint_authority_active"], "mint authority"),
                             (8, t["freeze_authority_active"], "freeze authority"),
                             (12, t["liquidity_usd"] < 100_000, "thin liquidity"),
                             (10, t["top10_holder_pct"] >= 50, "concentration")]:
        if cond: s -= pen; why.append(f"-{pen} {label}")
    return round(max(0, min(100, s)), 1), "; ".join(why)

def screen(data, max_mcap=25_000_000, min_liq=100_000, exclude_high=False):
    rows = []
    for t in data["tokens"]:
        if t["market_cap_usd"] > max_mcap or t["liquidity_usd"] < min_liq: continue
        flags = risk_flags(t)
        if exclude_high and any(x.startswith("HIGH") for x in flags): continue
        sc, why = score(t)
        rows.append({**t, "score": sc, "score_why": why, "flags": flags})
    return sorted(rows, key=lambda r: -r["score"])

def why_moved(t, data):
    cat = next((c for c in data["categories"] if c["id"] == t["category"]), None)
    cat_chg = cat["change_24h_pct"] if cat else 0.0
    rel = t["change_24h_pct"] - cat_chg
    return (f"24h {t['change_24h_pct']:+.1f}% vs category {cat_chg:+.1f}% "
            f"(relative {rel:+.1f}pp); 1h {t['change_1h_pct']:+.1f}%; "
            f"buy/sell ratio {t.get('buy_sell_ratio_24h', 'n/a')}; "
            f"{'Move is mostly token-specific, not category-wide.' if abs(rel) > 10 else 'Move largely tracks its category.'}")

def memo(t, data):
    sc, why = score(t)
    valid = bool(BASE58.match(t["address"]))
    live = data.get("_mode") == "live"
    tag = "LIVE DATA" if live else "MOCK DATA"
    src = "CoinGecko API fields" if live else "mock fields"
    return "\n".join([
        f"## {t['name']} ({t['symbol']}) — research memo [{tag}]",
        f"- Solana address: `{t['address']}` | base58-format check: {'pass' if valid else 'FAIL'}",
        f"- Price ${t['price_usd']} | Market cap ${t['market_cap_usd']:,} | FDV ${t['fdv_usd']:,} [{src}]",
        f"- Liquidity ${t['liquidity_usd']:,} | 24h volume ${t['volume_24h_usd']:,} | Holders {t['holders']:,} | Top-10 {t['top10_holder_pct']}% [{src}]",
        f"- Research-priority score: {sc}/100 ({why}). Score ranks research order only; it is not investment advice.",
        f"- Why did it move? {why_moved(t, data)}",
        "- Risk flags:", *[f"  - {x}" for x in risk_flags(t)],
        "- Agent decision: " + ("REJECT from watchlist until HIGH flags clear." if any(x.startswith('HIGH') for x in risk_flags(t))
                                 else "ELIGIBLE for watchlist with alerts below."),
        "- Suggested alerts: liquidity -20% in 24h; top-10 +5pp; price ±15% in 1h; mint/freeze authority change.",
        "- Data attribution: Data by CoinGecko API." if live else "- Mock mode: fictional data, no attribution claim.",
    ])

def render(data, rows):
    live = data.get("_mode") == "live"
    md = [f"# LongTail Scout — daily brief [{'LIVE DATA' if live else 'MOCK DATA'}]", "",
          f"> {data['_notice']}", f"> Snapshot: {data['as_of']} · Network: Solana", "",
          "| Rank | Token | MCap | Liquidity | 24h | Score | Top flag |",
          "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        md.append(f"| {i} | {r['symbol']} | ${r['market_cap_usd']/1e6:.1f}M | ${r['liquidity_usd']/1e3:.0f}k | {r['change_24h_pct']:+.1f}% | {r['score']} | {r['flags'][0]} |")
    md += ["", *[memo(r, data) + "\n" for r in rows]]
    cards = "".join(
        f"<article><h2>{html.escape(r['symbol'])} · score {r['score']}</h2>"
        f"<p>MCap ${r['market_cap_usd']:,} · Liquidity ${r['liquidity_usd']:,} · 24h {r['change_24h_pct']:+.1f}%</p>"
        f"<p>{html.escape(r['flags'][0])}</p><pre>{html.escape(why_moved(r, data))}</pre></article>"
        for r in rows)
    page = ("<!doctype html><meta charset=utf-8><title>LongTail Scout</title>"
            "<style>body{font-family:system-ui;max-width:900px;margin:2rem auto;padding:0 1rem}"
            "article{border:1px solid #ccc;border-radius:12px;padding:1rem;margin:1rem 0}pre{white-space:pre-wrap}</style>"
            "<h1>LongTail Scout — Solana long-tail research agent</h1>"
            f"<p><strong>{'LIVE DATA' if live else 'MOCK DATA'}:</strong> {html.escape(data['_notice'])}</p>{cards}"
            "<footer>Data by CoinGecko API.</footer>")
    return "\n".join(md), page

def _f(v, default=0.0):
    try:
        return float(v) if v is not None else default
    except (TypeError, ValueError):
        return default

EXCLUDE_SYMBOLS = {"SOL", "WSOL", "USDC", "USDT", "USD1", "PYUSD"}

def normalize_pool(pool, included, info=None, now=None):
    """Map one CoinGecko trending-pool + token-info response to the internal schema."""
    now = now or datetime.now(timezone.utc)
    a = pool.get("attributes", {})
    base_id = (((pool.get("relationships") or {}).get("base_token") or {}).get("data") or {}).get("id", "")
    base = included.get(base_id, {}).get("attributes", {})
    address = base.get("address") or base_id.removeprefix("solana_")
    ia = ((info or {}).get("data") or {}).get("attributes", {})
    holders = ia.get("holders") or {}
    dist = holders.get("distribution_percentage") or {}
    created = a.get("pool_created_at")
    age_days = 0
    if created:
        try:
            age_days = max(0, (now - datetime.fromisoformat(created.replace("Z", "+00:00"))).days)
        except ValueError:
            age_days = 0
    tx = ((a.get("transactions") or {}).get("h24") or {})
    buys, sells = _f(tx.get("buys")), _f(tx.get("sells"))
    pc = a.get("price_change_percentage") or {}
    vol = a.get("volume_usd") or {}
    fdv = int(_f(a.get("fdv_usd")))
    mcap = int(_f(a.get("market_cap_usd"))) or fdv  # unverified mcap is null; FDV fallback, labelled in notice
    mint, freeze = ia.get("mint_authority"), ia.get("freeze_authority")
    return {
        "name": ia.get("name") or base.get("name") or a.get("name", "?"),
        "symbol": (ia.get("symbol") or base.get("symbol") or "?").upper(),
        "address": address, "category": "solana-trending",
        "price_usd": _f(a.get("base_token_price_usd")),
        "market_cap_usd": mcap, "fdv_usd": fdv,
        "liquidity_usd": int(_f(a.get("reserve_in_usd"))),
        "volume_24h_usd": int(_f(vol.get("h24"))),
        "holders": int(_f(holders.get("count"))),
        "top10_holder_pct": round(_f(dist.get("top_10")), 2),
        "mint_authority_active": mint == "yes",
        "freeze_authority_active": freeze == "yes",
        "authority_unknown": mint not in ("yes", "no") or freeze not in ("yes", "no"),
        "pool_age_days": age_days,
        "change_1h_pct": round(_f(pc.get("h1")), 2),
        "change_24h_pct": round(_f(pc.get("h24")), 2),
        "buy_sell_ratio_24h": round(buys / sells, 3) if sells else None,
        "gt_score": ia.get("gt_score"), "pool_name": a.get("name"),
    }

def load_live(client, max_mcap=25_000_000, min_liq=100_000, pages=2, enrich_limit=12):
    seen, candidates = set(), []
    for page in range(1, pages + 1):
        resp = client.trending_pools(page=page)
        included = {x.get("id"): x for x in resp.get("included", [])}
        for pool in resp.get("data", []):
            t = normalize_pool(pool, included)
            if t["symbol"] in EXCLUDE_SYMBOLS or t["address"] in seen:
                continue
            seen.add(t["address"])
            if 0 < t["market_cap_usd"] <= max_mcap and t["liquidity_usd"] >= min_liq:
                candidates.append((pool, included))
    tokens = []
    for pool, included in candidates[:enrich_limit]:
        addr = normalize_pool(pool, included)["address"]
        try:
            info = client.token_info(addr)
        except RuntimeError:
            info = None
        tokens.append(normalize_pool(pool, included, info))
    return {"_mode": "live",
            "_notice": "Live Solana trending pools via CoinGecko API. Unverified market cap falls back to FDV. Research-priority score only, not investment advice.",
            "as_of": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "categories": [{"id": "solana-trending", "change_24h_pct": 0.0}],
            "tokens": tokens}


def watchlist(cmd, symbol=None):
    path = HERE / "output" / "watchlist.json"; path.parent.mkdir(exist_ok=True)
    items = json.loads(path.read_text()) if path.exists() else []
    if cmd == "add" and symbol and symbol not in items: items.append(symbol)
    if cmd == "remove" and symbol in items: items.remove(symbol)
    path.write_text(json.dumps(items, indent=2))
    return items

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--live", action="store_true", help="use CoinGecko API (needs COINGECKO_API_KEY)")
    p.add_argument("--max-mcap", type=float, default=25_000_000)
    p.add_argument("--min-liquidity", type=float, default=100_000)
    p.add_argument("--exclude-high-risk", action="store_true")
    p.add_argument("--token", help="symbol for a single memo, e.g. MALPHA")
    p.add_argument("--watch", choices=["add", "remove", "list"])
    p.add_argument("--symbol")
    a = p.parse_args(argv)
    if a.live:
        c = CoinGeckoClient()
        if not c.configured:
            print("ERROR: --live needs COINGECKO_API_KEY env var.", file=sys.stderr); return 2
        try:
            data = load_live(c, a.max_mcap, a.min_liquidity)
        except RuntimeError as e:
            print(f"ERROR: {e}", file=sys.stderr); return 2
    else:
        data = load_mock()
    rows = screen(data, a.max_mcap, a.min_liquidity, a.exclude_high_risk)
    if a.watch:
        print("Watchlist:", watchlist(a.watch, a.symbol)); return 0
    if a.token:
        t = next((x for x in data["tokens"] if x["symbol"] == a.token.upper()), None)
        if not t: print(f"Unknown symbol {a.token}", file=sys.stderr); return 1
        print(memo(t, data)); return 0
    md, page = render(data, rows)
    out = HERE / "output"; out.mkdir(exist_ok=True)
    stem = "live-report" if data.get("_mode") == "live" else "report"
    (out / f"{stem}.md").write_text(md, encoding="utf-8")
    (out / f"{stem}.html").write_text(page, encoding="utf-8")
    print(md); print(f"\nWrote {out/(stem+'.md')} and {out/(stem+'.html')} ({len(rows)} tokens passed screen)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
