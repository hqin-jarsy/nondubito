#!/usr/bin/env python3
"""Regression checks for llms.txt, W3C TDM opt-in, and AI crawler robots.txt rules."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AiPolicyTests(unittest.TestCase):
    def test_tdmrep_json_explicitly_opts_in_to_text_and_data_mining(self) -> None:
        tdm_path = ROOT / ".well-known" / "tdmrep.json"
        self.assertTrue(tdm_path.is_file())
        rules = json.loads(tdm_path.read_text(encoding="utf-8"))
        self.assertEqual(rules, [{"location": "/", "tdm-reservation": 0}])

    def test_robots_txt_allows_ai_search_training_and_naver_yeti(self) -> None:
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        for agent in (
            "Yeti",
            "OAI-SearchBot",
            "ChatGPT-User",
            "GPTBot",
            "Claude-SearchBot",
            "ClaudeBot",
            "PerplexityBot",
            "Google-Extended",
            "Applebot-Extended",
            "CCBot",
            "Baiduspider",
            "*",
        ):
            self.assertIn(f"User-agent: {agent}\nAllow: /", robots)
        self.assertNotIn("Disallow: /", robots)
        self.assertNotIn("sitemap-ko.xml", robots)
        self.assertIn("Sitemap: https://nondubito.net/sitemap.xml", robots)

    def test_llms_txt_exists_and_all_nondubito_urls_resolve_locally(self) -> None:
        llms_path = ROOT / "llms.txt"
        self.assertTrue(llms_path.is_file())
        text = llms_path.read_text(encoding="utf-8")
        self.assertIn("CC BY 4.0", text)
        self.assertIn("https://self-as-an-end.net", text)
        self.assertIn("https://nondubito.net/.well-known/tdmrep.json", text)

        urls = re.findall(r"https://nondubito\.net/[^\s)\]`\"'>]*", text)
        self.assertGreater(len(urls), 30)
        for raw_url in urls:
            url = raw_url.rstrip(".,;:")
            if "..." in url:
                continue
            rel = url.removeprefix("https://nondubito.net/")
            if rel == "":
                local = ROOT / "index.html"
            elif rel.endswith("/"):
                local = ROOT / rel / "index.html"
            else:
                local = ROOT / rel
            self.assertTrue(local.is_file(), f"Broken URL in llms.txt: {url} -> {local}")


if __name__ == "__main__":
    unittest.main()
