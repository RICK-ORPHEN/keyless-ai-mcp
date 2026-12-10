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
# The plugin lives in its own subfolder so that the Anthropic plugin directory
# scans only shipped files (tests/ and CI stay outside the submitted folder).
PLUGIN_DIR = "plugins/keyless-ai"
MARKETPLACE = ".claude-plugin/marketplace.json"
# Files that ship to users through `/plugin install`.
PLUGIN_FILES = [
    f"{PLUGIN_DIR}/.claude-plugin/plugin.json",
    f"{PLUGIN_DIR}/.mcp.json",
    f"{PLUGIN_DIR}/skills/keyless-ai/SKILL.md",
]
SKILL = f"{PLUGIN_DIR}/skills/keyless-ai/SKILL.md"
# Only prose, manifests and the listing icon (found by path, never named in settings) may ship.
ALLOWED_SUFFIXES = {".json", ".md", ".png"}
URL_RE = re.compile(r"https?://[^\s\"'<>)`]+")


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def plugin_texts():
    out = {}
    for rel in PLUGIN_FILES + [MARKETPLACE]:
        out[rel] = (ROOT / rel).read_text(encoding="utf-8")
    for p in (ROOT / PLUGIN_DIR).rglob("*"):
        if p.is_file() and p.suffix != ".png":
            out[str(p.relative_to(ROOT))] = p.read_text(encoding="utf-8")
    return out


class PluginShape(unittest.TestCase):
    def test_files_exist(self):
        for rel in PLUGIN_FILES + [MARKETPLACE]:
            self.assertTrue((ROOT / rel).is_file(), rel)

    def test_manifest_and_marketplace_agree(self):
        plugin = load(f"{PLUGIN_DIR}/.claude-plugin/plugin.json")
        market = load(MARKETPLACE)
        self.assertEqual(plugin["name"], "keyless-ai")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertTrue(market["name"])
        self.assertTrue(market["owner"]["name"])
        entries = {p["name"]: p for p in market["plugins"]}
        self.assertIn(plugin["name"], entries)
        self.assertEqual(entries[plugin["name"]]["source"], f"./{PLUGIN_DIR}")
        self.assertEqual(entries[plugin["name"]]["version"], plugin["version"])

    def test_mcp_points_to_production_endpoint(self):
        servers = load(f"{PLUGIN_DIR}/.mcp.json")["mcpServers"]
        self.assertEqual(list(servers), ["keyless-ai"])
        self.assertEqual(servers["keyless-ai"], {"type": "http", "url": MCP_ENDPOINT})
        registry_urls = [r["url"] for r in load("server.json")["remotes"]]
        self.assertIn(MCP_ENDPOINT, registry_urls)

    def test_skill_frontmatter(self):
        text = (ROOT / SKILL).read_text(encoding="utf-8")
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

    def test_privacy_and_no_image_in_settings(self):
        # The directory refuses image/font files named in the plugin's settings.
        plugin = load(f"{PLUGIN_DIR}/.claude-plugin/plugin.json")
        self.assertNotIn("icon", plugin)
        for rel, text in plugin_texts().items():
            self.assertNotRegex(text, r"\.(png|jpe?g|gif|svg|webp|ico|ttf|otf|woff2?)\b", rel)
        self.assertTrue(plugin["privacyPolicyUrl"].startswith("https://www.keyless-ai.com/legal/"))

    def test_submitted_folder_ships_only_prose_and_manifests(self):
        files = [p for p in (ROOT / PLUGIN_DIR).rglob("*") if p.is_file()]
        self.assertTrue(files)
        for p in files:
            self.assertIn(p.suffix, ALLOWED_SUFFIXES, str(p.relative_to(ROOT)))
        self.assertFalse((ROOT / PLUGIN_DIR / "tests").exists())
        self.assertFalse((ROOT / PLUGIN_DIR / "bin").exists())
        icon = ROOT / PLUGIN_DIR / ".claude-plugin/icon.png"
        self.assertEqual(icon.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_publisher_name_is_the_product(self):
        # "SQUAREONE Inc." was flagged as similar to an existing publisher.
        plugin = load(f"{PLUGIN_DIR}/.claude-plugin/plugin.json")
        market = load(MARKETPLACE)
        names = [plugin["author"]["name"], market["owner"]["name"]] + [
            p["author"]["name"] for p in market["plugins"]
        ]
        for name in names:
            self.assertEqual(name, "Keyless AI")

    def test_directory_listing_fields(self):
        # Anthropic's directory form reads displayName, author.url and homepage.
        plugin = load(f"{PLUGIN_DIR}/.claude-plugin/plugin.json")
        self.assertEqual(plugin["displayName"], "Keyless AI")
        self.assertEqual(
            plugin["author"]["url"],
            "https://www.keyless-ai.com/?utm_source=claude-plugin"
            "&utm_medium=directory&utm_campaign=anthropic-directory",
        )
        # The form's Links -> Homepage is prefilled from plugin.json homepage.
        self.assertEqual(plugin["homepage"], plugin["author"]["url"])

    def test_signup_entry_is_linked(self):
        text = (ROOT / SKILL).read_text(encoding="utf-8")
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
