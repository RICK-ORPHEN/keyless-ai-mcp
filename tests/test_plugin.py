"""Checks for the Claude Code plugin shape of this repository (no third-party deps).

Run: python3 -m unittest discover -s tests -v
"""
import json
import pathlib
import re
import unittest
from urllib.parse import parse_qs, urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
MCP_ENDPOINT = "https://app.keyless-ai.com/api/mcp"
# Files that ship to users through `/plugin install`.
PLUGIN_FILES = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".mcp.json",
    "skills/keyless-ai/SKILL.md",
]
URL_RE = re.compile(r"https?://[^\s\"'<>)`]+")


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def plugin_texts():
    out = {}
    for rel in PLUGIN_FILES:
        out[rel] = (ROOT / rel).read_text(encoding="utf-8")
    for p in (ROOT / "skills").rglob("*"):
        if p.is_file():
            out[str(p.relative_to(ROOT))] = p.read_text(encoding="utf-8")
    return out


class PluginShape(unittest.TestCase):
    def test_files_exist(self):
        for rel in PLUGIN_FILES:
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_manifest_and_marketplace_agree(self):
        plugin = load(".claude-plugin/plugin.json")
        market = load(".claude-plugin/marketplace.json")
        self.assertEqual(plugin["name"], "keyless-ai")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertTrue(market["name"])
        self.assertTrue(market["owner"]["name"])
        entries = {p["name"]: p for p in market["plugins"]}
        self.assertIn(plugin["name"], entries)
        self.assertEqual(entries[plugin["name"]]["source"], "./")
        self.assertEqual(entries[plugin["name"]]["version"], plugin["version"])

    def test_mcp_points_to_production_endpoint(self):
        servers = load(".mcp.json")["mcpServers"]
        self.assertEqual(list(servers), ["keyless-ai"])
        self.assertEqual(servers["keyless-ai"], {"type": "http", "url": MCP_ENDPOINT})
        registry_urls = [r["url"] for r in load("server.json")["remotes"]]
        self.assertIn(MCP_ENDPOINT, registry_urls)

    def test_skill_frontmatter(self):
        text = (ROOT / "skills/keyless-ai/SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertRegex(m.group(1), r"(?m)^name: keyless-ai$")
        self.assertRegex(m.group(1), r"(?m)^description: .{40,}")
        for tool in ("keyless_status", "keyless_diagnose", "keyless_call"):
            self.assertIn(tool, text)

    def test_every_keyless_link_carries_claude_plugin_utm(self):
        seen = 0
        for rel, text in plugin_texts().items():
            for url in URL_RE.findall(text):
                host = urlparse(url).hostname or ""
                if not host.endswith("keyless-ai.com") or url == MCP_ENDPOINT or urlparse(url).path.startswith("/legal/"):
                    continue
                seen += 1
                q = parse_qs(urlparse(url).query)
                self.assertEqual(q.get("utm_source"), ["claude-plugin"], f"{rel}: {url}")
        self.assertGreaterEqual(seen, 3)

    def test_icon_and_privacy(self):
        plugin = load(".claude-plugin/plugin.json")
        icon = ROOT / plugin["icon"]
        self.assertTrue(icon.is_file())
        self.assertEqual(icon.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        self.assertTrue(plugin["privacyPolicyUrl"].startswith("https://www.keyless-ai.com/legal/"))

    def test_signup_entry_is_linked(self):
        text = (ROOT / "skills/keyless-ai/SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"https://app\.keyless-ai\.com/signup\?utm_source=claude-plugin")

    def test_no_secrets_or_internal_addresses(self):
        bad = [
            r"\bsk-[A-Za-z0-9_-]{16,}", r"\bghp_[A-Za-z0-9]{20,}", r"\bgithub_pat_",
            r"\bkl_(live|test)_", r"\bwhsec_", r"\beyJ[A-Za-z0-9_-]{20,}\.",
            r"\b127\.0\.0\.1\b", r"\blocalhost\b", r"\b100\.\d+\.\d+\.\d+\b", r"\.ts\.net\b",
            r"\bin\.square-one\.co\.jp\b", r"supabase\.co\b",
        ]
        for rel, text in plugin_texts().items():
            for pat in bad:
                self.assertIsNone(re.search(pat, text), f"{rel} matches {pat}")
            for url in URL_RE.findall(text):
                if urlparse(url).hostname == "github.com":
                    self.assertTrue(
                        url.startswith("https://github.com/RICK-ORPHEN/keyless-ai-mcp"), f"{rel}: {url}"
                    )


if __name__ == "__main__":
    unittest.main()
