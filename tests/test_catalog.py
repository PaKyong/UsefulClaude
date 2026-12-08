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
    render_index,
    validate_entry,
)

SAMPLE = """---
id: superpowers
name: superpowers
kind: plugin
categories: [planning, quality]
verdict: recommended
evidence: multiple
summary: 만들기 전에 설계부터 하게 하는 작업 방식 모음
start: 만들고 싶은 것을 말하면 질문부터 한다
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
        "summary": "만들기 전에 설계부터 하게 한다",
        "start": "만들고 싶은 것을 말하면 질문부터 한다",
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

    def test_try_with_single_source_evidence_is_ok(self):
        self.assertEqual(validate_entry(good(verdict="try", evidence="single"), IDS), [])

    def test_tool_entry_needs_install_grants_scope(self):
        entry = good()
        del entry["install"], entry["grants"], entry["scope"]
        self.assertEqual(len(validate_entry(entry, IDS)), 3)

    def test_long_name_or_summary_is_error(self):
        self.assertEqual(validate_entry(good(name="가" * 60, summary="나" * 160), IDS), [])
        errs = validate_entry(good(name="가" * 61), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("60자", errs[0])
        errs = validate_entry(good(summary="나" * 161), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("160자", errs[0])

    def test_install_with_shell_symbols_is_error(self):
        for ch in ";|&$`<>":
            with self.subTest(symbol=ch):
                errs = validate_entry(good(install=f"claude plugin install a@b {ch} x"), IDS)
                self.assertEqual(len(errs), 1)
                self.assertIn("셸 기호", errs[0])
                self.assertIn(ch, errs[0])

    def test_install_with_capital_placeholder_is_fine(self):
        entry = good(install="claude plugin install a@b (그 뒤 /a:configure YOUR_BOT_TOKEN)")
        self.assertEqual(validate_entry(entry, IDS), [])

    def test_start_required_for_recommended_and_try(self):
        for verdict in ("recommended", "try"):
            entry = good(verdict=verdict, evidence="multiple")
            del entry["start"]
            errs = validate_entry(entry, IDS)
            self.assertEqual(len(errs), 1, errs)
            self.assertIn("start", errs[0])

    def test_start_optional_for_watch_and_rejected(self):
        for verdict in ("watch", "rejected"):
            entry = good(verdict=verdict)
            del entry["start"]
            self.assertEqual(validate_entry(entry, IDS), [])

    def test_start_length_limit(self):
        self.assertEqual(validate_entry(good(start="가" * 200), IDS), [])
        errs = validate_entry(good(start="가" * 201), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("200", errs[0])

    def test_start_may_have_backticks_and_shell_characters(self):
        self.assertEqual(validate_entry(good(start="`/plan 할 일` 또는 `a | b`"), IDS), [])

    def test_start_as_list_is_error(self):
        errs = validate_entry(good(start=["가", "나"]), IDS)
        self.assertTrue(any("start" in e for e in errs), errs)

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

    def test_list_in_choice_key_is_error_not_crash(self):
        errs = validate_entry(good(kind=["method"]), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("kind", errs[0])

    def test_list_in_text_key_is_error(self):
        errs = validate_entry(good(name=["베타", "superpowers"]), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("name", errs[0])

    def test_signals_list_is_ok(self):
        self.assertEqual(validate_entry(good(signals=["package:expo", "file:*.tf"]), IDS), [])

    def test_signals_must_be_list_and_valid(self):
        errs = validate_entry(good(signals="package:expo"), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("signals는 목록으로", errs[0])
        errs = validate_entry(good(signals=["npm:x"]), IDS)
        self.assertEqual(len(errs), 1)
        self.assertIn("npm:x", errs[0])


class CategoriesSignalsTest(unittest.TestCase):
    def cats(self, **signals):
        cats = [dict(c) for c in load_categories(CATALOG / "categories.json")]
        for c in cats:
            c.pop("signals", None)
            if c["id"] in signals:
                c["signals"] = signals[c["id"]]
        return cats

    def test_project_category_with_good_signals_is_ok(self):
        self.assertEqual(catalog.validate_categories(self.cats(web=["package:next"])), [])

    def test_common_category_with_signals_is_error(self):
        errs = catalog.validate_categories(self.cats(git=["file:.gitignore"]))
        self.assertEqual(len(errs), 1)
        self.assertIn("git", errs[0])

    def test_bad_category_signal_is_error(self):
        errs = catalog.validate_categories(self.cats(web=["npm:next"]))
        self.assertEqual(len(errs), 1)
        self.assertIn("web", errs[0])
        errs = catalog.validate_categories(self.cats(web="package:next"))
        self.assertEqual(len(errs), 1)

    def test_real_categories_are_valid(self):
        self.assertEqual(catalog.validate_categories(load_categories(CATALOG / "categories.json")), [])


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

    def test_list_shaped_name_fails_check_with_file_name(self):
        self.add("superpowers", SAMPLE.replace("name: superpowers", "name: [베타, superpowers]"))
        code, out = self.run_main("check")
        self.assertEqual(code, 1)
        self.assertIn("superpowers.md", out)
        code, out = self.run_main("index")
        self.assertEqual(code, 1)
        self.assertIn("superpowers.md", out)

    def test_check_command_fails_on_cap(self):
        for i in range(13):
            self.add(f"e{i}", SAMPLE.replace("id: superpowers", f"id: e{i}").replace("verdict: recommended", "verdict: watch"))
        code, out = self.run_main("check")
        self.assertEqual(code, 1)
        self.assertIn("12개까지", out)

    def test_broken_file_does_not_stop_other_entries(self):
        self.add("broken", "## 무엇인가\n")
        self.add("fine")
        entries, errors = load_entries(self.dir / "entries", IDS)
        self.assertEqual([e["id"] for e in entries], ["fine"])
        self.assertEqual(len(errors), 1)
        code, _ = self.run_main("check")
        self.assertEqual(code, 1)


CATEGORIES = load_categories(CATALOG / "categories.json")


CATEGORIES = load_categories(CATALOG / "categories.json")


def many(count, categories, recommended=0):
    """같은 분야의 설명 파일 count개. 앞의 recommended개만 추천."""
    return [
        good(id=f"e{i}", name=f"e{i}", categories=categories,
             verdict="recommended" if i < recommended else "watch")
        for i in range(count)
    ]


class CapsTest(unittest.TestCase):
    def test_category_with_13_entries_is_error(self):
        errs = catalog.check_caps(many(13, ["quality"]), CATEGORIES)
        self.assertEqual(len(errs), 1)
        self.assertIn("코드 품질", errs[0])
        self.assertIn("13", errs[0])
        self.assertIn("12개까지", errs[0])

    def test_category_with_4_recommended_is_error(self):
        errs = catalog.check_caps(many(4, ["quality"], recommended=4), CATEGORIES)
        self.assertEqual(len(errs), 1)
        self.assertIn("추천", errs[0])
        self.assertIn("4", errs[0])

    def test_entry_counts_in_each_of_its_categories(self):
        errs = catalog.check_caps(many(4, ["web", "game"], recommended=4), CATEGORIES)
        self.assertEqual(len(errs), 2)

    def test_12_entries_and_3_recommended_is_fine(self):
        self.assertEqual(catalog.check_caps(many(12, ["quality"], recommended=3), CATEGORIES), [])


class RenderIndexTest(unittest.TestCase):
    def test_entry_appears_under_each_of_its_categories(self):
        text = render_index([good(categories=["planning", "quality"])], CATEGORIES)
        self.assertEqual(text.count("[superpowers](entries/superpowers.md)"), 2)
        planning = text.split("### 기획·설계")[1].split("###")[0]
        quality = text.split("### 코드 품질")[1].split("###")[0]
        self.assertIn("superpowers", planning)
        self.assertIn("superpowers", quality)

    def test_empty_category_says_not_yet(self):
        text = render_index([], CATEGORIES)
        self.assertEqual(text.count("아직 없음"), 14)

    def test_groups_and_categories_follow_file_order(self):
        text = render_index([], CATEGORIES)
        self.assertLess(text.index("## 프로젝트 종류"), text.index("### 웹 서비스"))
        self.assertLess(text.index("### 게임"), text.index("## 공통 작업"))
        self.assertLess(text.index("## 공통 작업"), text.index("### 기획·설계"))

    def test_order_is_recommended_try_watch_rejected_then_name(self):
        entries = [
            good(id="d-rejected", name="d", verdict="rejected"),
            good(id="b-rec", name="b", verdict="recommended"),
            good(id="c-watch", name="c", verdict="watch"),
            good(id="e-try", name="e", verdict="try"),
            good(id="a-rec", name="a", verdict="recommended"),
        ]
        text = render_index(entries, CATEGORIES)
        order = [text.index(f"entries/{i}.md") for i in ("a-rec", "b-rec", "e-try", "c-watch", "d-rejected")]
        self.assertEqual(order, sorted(order))

    def test_pipe_in_summary_is_escaped(self):
        text = render_index([good(summary="A | B")], CATEGORIES)
        self.assertIn("A \\| B", text)

    def test_labels_are_korean(self):
        text = render_index([good()], CATEGORIES)
        for word in ("추천", "플러그인", "여러 곳"):
            self.assertIn(word, text)
        self.assertNotIn("recommended", text)


class IndexCommandTest(CatalogDirTest):
    def test_index_writes_readme(self):
        self.add("one")
        code, _ = self.run_main("index")
        self.assertEqual(code, 0)
        readme = (self.dir / "README.md").read_text(encoding="utf-8")
        self.assertIn("entries/one.md", readme)

    def test_index_check_fails_when_stale_and_passes_after_index(self):
        self.add("one")
        self.run_main("index")
        self.add("two")
        code, out = self.run_main("index", "--check")
        self.assertEqual(code, 1)
        self.assertIn("index", out)
        self.run_main("index")
        code, _ = self.run_main("index", "--check")
        self.assertEqual(code, 0)

    def test_index_check_fails_when_readme_missing(self):
        self.add("one")
        code, _ = self.run_main("index", "--check")
        self.assertEqual(code, 1)

    def test_index_refuses_when_entries_have_errors(self):
        self.add("broken", "## 무엇인가\n")
        code, out = self.run_main("index")
        self.assertEqual(code, 1)
        self.assertIn("broken.md", out)
        self.assertFalse((self.dir / "README.md").exists())


if __name__ == "__main__":
    unittest.main()
