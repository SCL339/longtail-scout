"""CoinGecko API access. Key is read only from COINGECKO_API_KEY env var.

Endpoints verified against official CoinGecko docs on 2026-12-09:
- GET /onchain/networks/solana/trending_pools
- GET /onchain/networks/solana/tokens/{address}/info
- GET /coins/categories
No key is bundled, logged, or written to disk by this module.
"""
import json, os, urllib.request, urllib.parse, urllib.error

BASE_URL = os.environ.get("COINGECKO_BASE_URL", "https://pro-api.coingecko.com/api/v3")

class CoinGeckoClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("COINGECKO_API_KEY", "")
    @property
    def configured(self):
        return bool(self.api_key)
    def get(self, path, params=None):
        if not self.configured:
            raise RuntimeError("COINGECKO_API_KEY not set; staying in mock mode. See README.")
        url = BASE_URL.rstrip("/") + "/" + path.lstrip("/")
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            "x-cg-pro-api-key": self.api_key, "accept": "application/json",
            "user-agent": "LongTailScout/0.2"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            # Surface official error_code/message for diagnosis; never echo key.
            detail = ""
            try:
                body = e.read().decode("utf-8", "ignore")
                st = (json.loads(body).get("status") or {})
                code, msg = st.get("error_code"), st.get("error_message")
                if code or msg:
                    detail = f" error_code={code} {msg}".replace(self.api_key, "<key>")[:200]
            except Exception:
                pass
            raise RuntimeError(f"CoinGecko API HTTP {e.code} for {path}.{detail}") from None
    def trending_pools(self, page=1, duration="24h"):
        return self.get("onchain/networks/solana/trending_pools",
                        {"include": "base_token,quote_token,dex", "page": page, "duration": duration})
    def token_info(self, address):
        return self.get(f"onchain/networks/solana/tokens/{address}/info")
    def categories(self):
        return self.get("coins/categories")
