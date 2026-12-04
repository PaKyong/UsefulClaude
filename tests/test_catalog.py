import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "plugins" / "toolkit" / "catalog"
sys.path.insert(0, str(ROOT / "plugins" / "toolkit" / "scripts"))

import contextlib
import io

import catalog  # noqa: E402
from catalog import (  # noqa: E402
    EntryError,
    load_categories,
    load_entries,
    parse_entry,
    validate_entry,
)

SAMPLE = """---
id: superpowers
name: superpowers
kind: plugin
categories: [planning, quality]
verdict: recommended
evidence: multiple
tried: 이 저장소에서 설계와 계획 단계에 사용 (2026-12-04)
summary: 만들기 전에 설계부터 하게 하는 작업 방식 모음
install: claude plugin install superpowers@claude-plugins-official
grants: 세션을 시작할 때마다 안내문을 끼워 넣는다
scope: user
sources:
  - https://github.com/obra/superpowers
  - https://example.com/second-source
checked: 2026-12-04
---

## 무엇인가

설명.

## 왜 이렇게 판단했나

이유.
"""


class TempDirTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path


class ParseEntryTest(TempDirTest):
    def test_reads_scalars_lists_and_body(self):
        entry = parse_entry(self.write("a.md", SAMPLE))
        self.assertEqual(entry["id"], "superpowers")
        self.assertEqual(entry["categories"], ["planning", "quality"])
        self.assertEqual(
            entry["sources"],
            ["https://github.com/obra/superpowers", "https://example.com/second-source"],
        )
        self.assertIn("## 무엇인가", entry["_body"])

    def test_value_with_colon_splits_on_first_only(self):
        entry = parse_entry(
            self.write(
                "a.md",
                '---\nid: a\nsummary: "설계: 먼저 한다"\nsources:\n  - https://x.dev/a:b\n---\n',
            )
        )
        self.assertEqual(entry["summary"], "설계: 먼저 한다")
        self.assertEqual(entry["sources"], ["https://x.dev/a:b"])

    def test_missing_front_matter_raises_entry_error_with_file_name(self):
        with self.assertRaises(EntryError) as ctx:
            parse_entry(self.write("broken.md", "## 무엇인가\n"))
        self.assertIn("broken.md", str(ctx.exception))

    def test_unclosed_front_matter_raises_entry_error(self):
        with self.assertRaises(EntryError):
            parse_entry(self.write("b.md", "---\nid: b\n"))


class CategoriesTest(unittest.TestCase):
    def test_has_14_categories_8_project_6_common(self):
        cats = load_categories(CATALOG / "categories.json")
        self.assertEqual(len(cats), 14)
        self.assertEqual(sum(c["group"] == "project" for c in cats), 8)
        self.assertEqual(
            cats[-1],
            {"id": "teams", "name": "팀·역할 나누기와 자동화", "group": "common"},
        )


IDS = {c["id"] for c in load_categories(CATALOG / "categories.json")}


def good(**changes):
    """문제 없는 설명 파일 dict. 바꿀 항목만 넘긴다."""
    entry = {
        "id": "superpowers",
        "name": "superpowers",
        "kind": "plugin",
        "categories": ["planning"],
        "verdict": "recommended",
        "evidence": "multiple",
        "tried": "조사만 함",
        "summary": "만들기 전에 설계부터 하게 한다",
        "install": "claude plugin install superpowers@claude-plugins-official",
        "grants": "세션을 시작할 때 안내문을 끼워 넣는다",
        "scope": "user",
        "sources": ["https://github.com/obra/superpowers"],
        "checked": "2026-12-04",
        "_body": "## 무엇인가\n\n설명.\n\n## 왜 이렇게 판단했나\n\n이유.\n",
        "_path": Path("superpowers.md"),
    }
    entry.update(changes)
    return entry


class ValidateEntryTest(unittest.TestCase):
    def test_good_entry_has_no_errors(self):
        self.assertEqual(validate_entry(good(), IDS), [])

    def test_unknown_category_lists_valid_ones(self):
        errs = validate_entry(good(categories=["frontend"]), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("frontend", errs[0])
        self.assertIn("web", errs[0])

    def test_recommended_with_single_source_evidence_is_error(self):
        errs = validate_entry(good(verdict="recommended", evidence="single"), IDS)
        self.assertEqual(len(errs), 1)

    def test_tool_entry_needs_install_grants_scope(self):
        entry = good()
        del entry["install"], entry["grants"], entry["scope"]
        self.assertEqual(len(validate_entry(entry, IDS)), 3)

    def test_method_entry_does_not_need_install(self):
        entry = good(kind="method")
        del entry["install"], entry["grants"], entry["scope"]
        self.assertEqual(validate_entry(entry, IDS), [])

    def test_id_must_match_file_name(self):
        errs = validate_entry(good(_path=Path("other.md")), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("other", errs[0])

    def test_bad_date_is_error(self):
        self.assertEqual(len(validate_entry(good(checked="2026-13-40"), IDS)), 1)

    def test_source_must_be_link(self):
        self.assertEqual(len(validate_entry(good(sources=["공식 문서"]), IDS)), 1)

    def test_body_needs_two_headings(self):
        self.assertEqual(len(validate_entry(good(_body=""), IDS)), 2)

    def test_missing_required_key_is_named(self):
        entry = good()
        del entry["summary"]
        errs = validate_entry(entry, IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("summary", errs[0])

    def test_unknown_kind_verdict_evidence_are_errors(self):
        errs = validate_entry(good(kind="app", verdict="good", evidence="lots"), IDS)
        self.assertEqual(len(errs), 3)


class CatalogDirTest(TempDirTest):
    """임시 폴더에 작은 목록을 만든다."""

    def setUp(self):
        super().setUp()
        (self.dir / "entries").mkdir()
        (self.dir / "categories.json").write_text(
            (CATALOG / "categories.json").read_text(encoding="utf-8"), encoding="utf-8"
        )

    def add(self, entry_id, text=None):
        text = SAMPLE.replace("id: superpowers", f"id: {entry_id}") if text is None else text
        (self.dir / "entries" / f"{entry_id}.md").write_text(text, encoding="utf-8")

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = catalog.main([*args, "--catalog", str(self.dir)])
        return code, out.getvalue()


class CheckCommandTest(CatalogDirTest):
    def test_exit_0_and_count_when_all_good(self):
        self.add("one")
        self.add("two")
        code, out = self.run_main("check")
        self.assertEqual(code, 0)
        self.assertIn("설명 파일 2개", out)

    def test_exit_1_and_file_name_when_bad(self):
        self.add("broken", "## 무엇인가\n")
        code, out = self.run_main("check")
        self.assertEqual(code, 1)
        self.assertIn("broken.md", out)

    def test_broken_file_does_not_stop_other_entries(self):
        self.add("broken", "## 무엇인가\n")
        self.add("fine")
        entries, errors = load_entries(self.dir / "entries", IDS)
        self.assertEqual([e["id"] for e in entries], ["fine"])
        self.assertEqual(len(errors), 1)
        code, _ = self.run_main("check")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
