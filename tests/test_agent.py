import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent

class TestAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.data = agent.load_mock()
    def test_mock_labelled(self): self.assertIn("MOCK", self.data["_notice"])
    def test_screen_filters_thin_liquidity(self):
        syms = [r["symbol"] for r in agent.screen(self.data)]
        self.assertNotIn("MGAMMA", syms); self.assertNotIn("MZETA", syms); self.assertIn("MALPHA", syms)
    def test_high_risk_excluded(self):
        rows = agent.screen(self.data, exclude_high=True)
        self.assertTrue(all(not f.startswith("HIGH") for r in rows for f in r["flags"]))
    def test_memo_grounded_and_labelled(self):
        m = agent.memo(self.data["tokens"][0], self.data)
        self.assertIn("MOCK DATA", m); self.assertIn("not investment advice", m)
    def test_score_bounds(self):
        for t in self.data["tokens"]: self.assertTrue(0 <= agent.score(t)[0] <= 100)
if __name__ == "__main__": unittest.main()

class TestLiveNormalize(unittest.TestCase):
    def test_normalize_pool(self):
        pool={"attributes":{"name":"TEST / SOL","base_token_price_usd":"0.01","fdv_usd":"2000000","market_cap_usd":None,"reserve_in_usd":"250000","pool_created_at":"2026-12-01T00:00:00Z","price_change_percentage":{"h1":"1.5","h24":"-4"},"volume_usd":{"h24":"50000"},"transactions":{"h24":{"buys":30,"sells":10}}},"relationships":{"base_token":{"data":{"id":"solana_Addr1111111111111111111111111111111111"}}}}
        inc={"solana_Addr1111111111111111111111111111111111":{"attributes":{"address":"Addr1111111111111111111111111111111111","name":"Test","symbol":"test"}}}
        info={"data":{"attributes":{"holders":{"count":1234,"distribution_percentage":{"top_10":"21.5"}},"mint_authority":"no","freeze_authority":"yes","gt_score":55}}}
        from datetime import datetime, timezone
        t=agent.normalize_pool(pool,inc,info,now=datetime(2026,12,9,tzinfo=timezone.utc))
        self.assertEqual(t["symbol"],"TEST"); self.assertEqual(t["market_cap_usd"],2000000)
        self.assertTrue(t["freeze_authority_active"]); self.assertEqual(t["pool_age_days"],8)
        self.assertEqual(t["buy_sell_ratio_24h"],3.0)
