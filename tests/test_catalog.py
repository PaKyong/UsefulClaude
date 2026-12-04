import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "plugins" / "toolkit" / "catalog"
sys.path.insert(0, str(ROOT / "plugins" / "toolkit" / "scripts"))

from catalog import EntryError, load_categories, parse_entry  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
