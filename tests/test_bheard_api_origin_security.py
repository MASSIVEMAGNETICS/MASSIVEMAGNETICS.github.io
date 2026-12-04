"""Regression tests for B Heard's API-origin selection boundary."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_SOURCE = ROOT / "bheardnetwork" / "bheard-api.js"
INDEX_SOURCE = ROOT / "bheardnetwork" / "index.html"
NOTES_SOURCE = ROOT / "bheardnetwork" / "BUILD_EVIDENCE.md"


class BHeardApiOriginSecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.api = API_SOURCE.read_text(encoding="utf-8")
        cls.index = INDEX_SOURCE.read_text(encoding="utf-8")
        cls.notes = NOTES_SOURCE.read_text(encoding="utf-8")
        start = cls.api.index("function candidates()")
        end = cls.api.index("async function probe", start)
        cls.candidates = cls.api[start:end]
        start = cls.api.index("function wireConnectForm()")
        end = cls.api.index("function init()", start)
        cls.connect_form = cls.api[start:end]

    def test_query_parameter_cannot_select_api_origin(self) -> None:
        self.assertNotIn("window.location.search", self.candidates)
        self.assertNotIn("URLSearchParams", self.candidates)
        self.assertIn("storeGet(LS_KEY)", self.candidates)

    def test_saved_origin_must_be_https_root_without_userinfo_query_or_fragment(self) -> None:
        for required in (
            "new URL(stored)",
            "parsed.protocol === 'https:'",
            "parsed.username === ''",
            "parsed.password === ''",
            "parsed.pathname === '/'",
            "parsed.search === ''",
            "parsed.hash === ''",
            "list.push(parsed.origin)",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.candidates)

    def test_manual_connection_validates_and_normalizes_https_origin(self) -> None:
        for required in (
            "new URL(value)",
            "parsed.protocol !== 'https:'",
            "parsed.username",
            "parsed.password",
            "parsed.pathname !== '/'",
            "parsed.search",
            "parsed.hash",
            "storeSet(LS_KEY, parsed.origin)",
            "trusted HTTPS origin",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.connect_form)

    def test_ui_and_build_notes_warn_against_untrusted_origins(self) -> None:
        self.assertIn("Only connect to an HTTPS API origin you control.", self.index)
        self.assertIn("URL query parameters never select a network origin.", self.notes)


if __name__ == "__main__":
    unittest.main()
