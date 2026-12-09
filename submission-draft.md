# Superteam Earn submission draft — LongTail Scout (AI Agents track)

> Draft only. Not submitted. Deadline: 2026-12-15 23:59 UTC (2026-12-16 07:59 Beijing).

## Title
LongTail Scout — Solana long-tail token research agent powered by CoinGecko data

## One-liner
An autonomous research agent that screens Solana long-tail tokens with CoinGecko onchain data, flags rug-style risks, explains why a token moved, and decides what deserves a watchlist slot — with every number grounded in an API field.

## Description
Solana launches thousands of long-tail tokens; manual due diligence (liquidity depth, holder concentration, mint/freeze authority, pool age) is slow and error-prone. LongTail Scout automates the first pass:

- **Screen** — pulls Solana trending pools from the CoinGecko API, filters to market cap ≤ $25M and liquidity ≥ $100k, excludes SOL/stablecoins, dedupes, and enriches up to 12 tokens with holder and authority data.
- **Risk flags** — mint/freeze authority still active, top-10 holder concentration, thin liquidity, pool age < 7 days, FDV > 2× market cap, violent 24h moves.
- **Transparent score** — 0–100 research-priority score with every +/- component printed. It ranks research order only; it is explicitly not a buy signal or investment advice.
- **Why-moved** — compares a token's 1h/24h move and buy/sell ratio against its category to separate idiosyncratic moves from sector-wide ones.
- **Autonomous decision** — HIGH risk flag → REJECT to watchlist with reasons (e.g. a token up +724% in 24h was still rejected on concentration/authority grounds in the live run); otherwise ELIGIBLE with suggested alert thresholds (liquidity −20%, top-10 +5pp, 1h ±15%, authority change).
- **Safety boundary** — never connects or signs a wallet, never trades. Research and monitoring only.

Live run on 2026-12-09 screened 12 Solana tokens from real CoinGecko data; the full report and screenshots are in the repository (`output/live-report.md`, `output/screenshots/`). A clearly-labelled mock mode runs with zero dependencies and no API key so judges can reproduce the pipeline offline; live mode is one environment variable away.

Data by CoinGecko API.

## How CoinGecko API is used
- `GET /onchain/networks/solana/trending_pools` — price, market cap/FDV, liquidity (reserve_in_usd), pool age, 1h/24h change, 24h volume and buy/sell counts.
- `GET /onchain/networks/solana/tokens/{address}/info` — holder count, top-10 distribution, mint/freeze authority, GT score.
- The API key is read only from the `COINGECKO_API_KEY` environment variable; it is never written to files or logs. `.env.example` ships with an empty value.

## How Solana is used
The monitored universe is Solana long-tail tokens and DEX pools via CoinGecko's Solana onchain data (network=solana); token addresses are base58-validated and the watchlist is keyed by Solana token address.

## Links (placeholders — fill after user confirmation)
- GitHub repository (public): <TODO: https://github.com/SCL339/longtail-scout>
- Demo video (≤3 min, public link): <TODO: YouTube/Loom/X URL — local file longtail-scout-demo-v2.mp4, 1m46s, not yet uploaded>
- Live demo / report: <TODO: repository link or hosted output/live-report.html>
- Superteam Earn profile: https://superteam.fun/earn/t/Chandler_Shu

## Run it
```bash
python3 agent.py                     # mock mode, no key needed
COINGECKO_API_KEY=... python3 agent.py --live   # real Solana data
python3 -m unittest discover -s tests -v         # 6 tests
```

## Built during the hackathon
Built from scratch during the Long Tail build window (Dec 2026): screening pipeline, risk rules, transparent scoring, why-moved analysis, watchlist decisions, CoinGecko live integration, demo video.

## Limitations (honest)
Single-snapshot data (no history series yet); scoring weights not backtested; no scheduled monitoring/push alerts yet.
