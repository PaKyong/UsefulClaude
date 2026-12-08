import contextlib
import http.client
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins" / "toolkit" / "scripts"))

import research  # noqa: E402
import catalog  # noqa: E402
from research import (  # noqa: E402
    SHOWN,
    SOURCES,
    ResearchError,
    _used_warning,
    catalog_plugin_ids,
    changelog_page,
    changelog_versions,
    changes,
    check_ref,
    compact_source,
    fetch_text,
    load_state,
    new_names,
    parse_marketplace,
    resolve_ref,
    room,
    split_shown,
    stale_entries,
    watched_changes,
)

CATALOG = ROOT / "plugins" / "toolkit" / "catalog"
CATEGORIES = catalog.load_categories(CATALOG / "categories.json")

OLD, NEW, NEWER = "a" * 40, "b" * 40, "c" * 40
MARKET_NAMES = {"official": "claude-plugins-official", "community": "claude-community"}


def raw(source, ref):
    repo, path = SOURCES[source]
    return f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"


def commits(source, as_of=None):
    repo, path = SOURCES[source]
    url = f"https://api.github.com/repos/{repo}/commits?path={path}&per_page=1"
    return url + (f"&until={as_of}T00:00:00Z" if as_of else "")


def plugin(n, description="설명", sha=OLD, **extra):
    data = {
        "name": n, "description": f"{n} {description}", "category": "development",
        "homepage": f"https://example.com/{n}",
        "source": {"source": "url", "url": f"https://github.com/x/{n}.git", "sha": sha},
    }
    data.update(extra)
    return data


def market(names, renames=None, source="official", description="설명", plugins=None):
    plugins = list(plugins or []) + [plugin(n, description) for n in names]
    return json.dumps({"name": MARKET_NAMES[source], "renames": renames or {}, "plugins": plugins})


def entry(id, categories, install=None, verdict="watch", checked="2026-12-07", name=None):
    e = {"id": id, "name": name or id, "kind": "plugin" if install else "method", "categories": categories,
         "verdict": verdict, "evidence": "multiple", "tried": "조사만 함", "summary": f"{id} 설명",
         "sources": [f"https://example.com/{id}"], "checked": checked}
    if install:
        e.update({"install": install, "grants": "없음", "scope": "user"})
    return e


def entry_text(e):
    lines = ["---"]
    for key, value in e.items():
        if key == "sources":
            lines += ["sources:"] + [f"  - {v}" for v in value]
        elif isinstance(value, list):
            lines.append(f"{key}: [{', '.join(value)}]")
        else:
            lines.append(f"{key}: {value}")
    return "\n".join(lines + ["---", "", "## 무엇인가", "", "설명.", "", "## 왜 이렇게 판단했나", "", "이유.", ""])


def write_catalog(folder, entries):
    (folder / "entries").mkdir(parents=True)
    shutil.copy(CATALOG / "categories.json", folder / "categories.json")
    for e in entries:
        (folder / "entries" / f"{e['id']}.md").write_text(entry_text(e), encoding="utf-8")
    return folder


def changelog(*versions):
    return "# Changelog\n\n" + "".join(f"## {v}\n\n- {v}에서 바뀐 것\n\n" for v in versions)


def fake_fetch(pages):
    calls = []

    def fetch(url):
        calls.append(url)
        if url not in pages:
            raise ResearchError(f"{url}를 읽지 못했다: 없음")
        return pages[url]

    fetch.calls = calls
    return fetch


def run_main(argv, fetch):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = research.main([str(a) for a in argv], fetch=fetch)
    return code, out.getvalue()


class FakeResponse:
    def __init__(self, url, body):
        self.url, self.body = url, body

    def geturl(self):
        return self.url

    def read(self):
        return self.body.encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FetchTest(unittest.TestCase):
    def test_fetch_refuses_other_hosts_and_redirects(self):
        called = []

        def opener(request, timeout):
            called.append(request.full_url)
            return FakeResponse("https://example.com/moved", "x")

        with self.assertRaises(ResearchError):
            fetch_text("https://example.com/x", opener=opener)
        self.assertEqual(called, [])
        with self.assertRaises(ResearchError) as caught:
            fetch_text(raw("official", OLD), opener=opener)
        self.assertIn("example.com", str(caught.exception))

        def good(request, timeout):
            return FakeResponse(request.full_url, "내용")

        self.assertEqual(fetch_text(raw("official", OLD), opener=good), "내용")

    def test_fetch_error_becomes_research_error(self):
        def broken(request, timeout):
            raise urllib.error.URLError("연결 안 됨")

        with self.assertRaises(ResearchError):
            fetch_text(raw("official", OLD), opener=broken)

        def limited(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", None, None)

        with self.assertRaises(ResearchError) as caught:
            fetch_text(commits("official"), opener=limited)
        self.assertIn("한 시간 60번", str(caught.exception))


    def test_fetch_incomplete_read_becomes_research_error(self):
        class Cut(FakeResponse):
            def read(self):
                raise http.client.IncompleteRead(b"part", 100)

        with self.assertRaises(ResearchError) as caught:
            fetch_text(raw("community", OLD), opener=lambda request, timeout: Cut(request.full_url, ""))
        self.assertIn("읽지 못했다", str(caught.exception))

class RefTest(unittest.TestCase):
    def test_refs_must_be_full_sha(self):
        self.assertEqual(check_ref(OLD), OLD)
        for bad in ("../../x/main", "abc123", "A" * 40, "main"):
            with self.subTest(ref=bad), self.assertRaises(ResearchError):
                check_ref(bad)

    def test_resolve_ref_with_and_without_date(self):
        fetch = fake_fetch({
            commits("official", "2026-12-04"): json.dumps([{"sha": OLD}]),
            commits("official"): json.dumps([{"sha": NEW}]),
            commits("community"): "[]",
        })
        self.assertEqual(resolve_ref("official", "2026-12-04", fetch), OLD)
        self.assertIn("until=2026-12-04T00:00:00Z", fetch.calls[-1])
        self.assertEqual(resolve_ref("official", None, fetch), NEW)
        self.assertNotIn("until=", fetch.calls[-1])
        with self.assertRaises(ResearchError):
            resolve_ref("community", None, fetch)


class ParseTest(unittest.TestCase):
    def test_parse_marketplace_skips_odd_plugins(self):
        text = json.dumps({
            "name": "claude-community",
            "renames": {"old": "new", "gone": None},
            "plugins": [{"name": "good"}, "string", {"description": "이름 없음"}, {"name": ["a"]}, {"name": ""}],
        })
        name, plugins, renames = parse_marketplace(text)
        self.assertEqual(name, "claude-community")
        self.assertEqual(list(plugins), ["good"])
        self.assertEqual(renames, {"old": "new", "gone": None})
        for broken in ("{", json.dumps({"plugins": "x"}), json.dumps([1])):
            with self.subTest(text=broken), self.assertRaises(ResearchError):
                parse_marketplace(broken)

    def test_changelog_versions_in_order(self):
        self.assertEqual(changelog_versions(changelog("2.1.3", "2.1.2", "2.0.0")), ["2.1.3", "2.1.2", "2.0.0"])
        self.assertEqual(changelog_versions("# Changelog\n"), [])


class NewNamesTest(unittest.TestCase):
    def test_new_names_skips_renamed_and_keeps_backlog(self):
        old = {"a": {}, "b": {}}
        new = {"a2": {}, "b": {}, "c": {}, "kept": {}}
        self.assertEqual(new_names(old, new, {"a": "a2"}, ["kept", "vanished"]), ["kept", "c"])

    def test_new_names_puts_backlog_first(self):
        old = {}
        new = {n: {} for n in ("a", "b", "y", "z")}
        self.assertEqual(new_names(old, new, {}, ["z", "y"]), ["y", "z", "a", "b"])

    def test_split_shown(self):
        names = [f"p{i:02d}" for i in range(SHOWN + 5)]
        shown, rest = split_shown(names)
        self.assertEqual(len(shown), SHOWN)
        self.assertEqual(rest, names[SHOWN:])


class StateTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.state = self.dir / "reports" / "research-state.json"

    def baseline_pages(self):
        return {
            commits("official", "2026-12-04"): json.dumps([{"sha": OLD}]),
            commits("community", "2026-12-04"): json.dumps([{"sha": OLD}]),
            commits("changelog", "2026-12-04"): json.dumps([{"sha": OLD}]),
            raw("changelog", OLD): changelog("2.1.330", "2.1.329"),
        }

    def write_baseline(self, backlog=None):
        state = {
            "recorded": "2026-12-04",
            "refs": {"official": OLD, "community": OLD, "changelog": OLD},
            "changelog_version": "2.1.330",
            "backlog": backlog or {"official": [], "community": []},
        }
        self.state.parent.mkdir(parents=True, exist_ok=True)
        self.state.write_text(json.dumps(state), encoding="utf-8")
        return self.state.read_text(encoding="utf-8")

    def test_record_as_of_writes_baseline(self):
        code, out = run_main(["record", "--state", self.state, "--as-of", "2026-12-04"], fake_fetch(self.baseline_pages()))
        self.assertEqual(code, 0, out)
        state = json.loads(self.state.read_text(encoding="utf-8"))
        self.assertEqual(state["recorded"], "2026-12-04")
        self.assertEqual(state["refs"], {"official": OLD, "community": OLD, "changelog": OLD})
        self.assertEqual(state["changelog_version"], "2.1.330")
        self.assertEqual(state["backlog"], {"official": [], "community": []})
        self.assertEqual(json.loads(out)["written"], str(self.state))

        before = self.state.read_text(encoding="utf-8")
        code, out = run_main(["record", "--state", self.state, "--as-of", "2026-12-05"], fake_fetch(self.baseline_pages()))
        self.assertEqual(code, 1)
        self.assertEqual(self.state.read_text(encoding="utf-8"), before)

    def test_record_refs_moves_only_shown_names(self):
        self.write_baseline()
        names = [f"p{i:02d}" for i in range(45)]
        fetch = fake_fetch({raw("official", OLD): market([]), raw("official", NEW): market(names)})
        code, out = run_main(["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 0, out)
        state = load_state(self.state)
        self.assertEqual(state["refs"]["official"], NEW)
        self.assertEqual(state["backlog"]["official"], names[SHOWN:])
        self.assertEqual(state["recorded"], date.today().isoformat())
        self.assertEqual(json.loads(out)["backlog"], {"official": 15, "community": 0})
        _, plugins, renames = parse_marketplace(market(names))
        self.assertEqual(new_names(plugins, plugins, renames, state["backlog"]["official"]), names[SHOWN:])

    def test_record_refs_needs_state_id_from_scan(self):
        self.write_baseline()
        names = [f"p{i:02d}" for i in range(45)]
        fetch = fake_fetch({raw("official", OLD): market([]), raw("official", NEW): market(names)})
        before = self.state.read_text(encoding="utf-8")
        for extra in ([], ["--state-id", "0" * 16]):
            with self.subTest(extra=extra):
                code, out = run_main(["record", "--state", self.state, *extra, "--refs", f"official={NEW}"], fetch)
                self.assertEqual(code, 1)
                self.assertEqual(self.state.read_text(encoding="utf-8"), before)
        seen = research.state_id(self.state)
        code, out = run_main(["record", "--state", self.state, "--state-id", seen, "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 0, out)
        after = self.state.read_text(encoding="utf-8")
        code, out = run_main(["record", "--state", self.state, "--state-id", seen, "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 1)
        self.assertIn("scan", out)
        self.assertEqual(self.state.read_text(encoding="utf-8"), after)
        self.assertEqual(len(load_state(self.state)["backlog"]["official"]), 15)

    def test_record_refs_partial_keeps_other_sources(self):
        self.write_baseline()
        fetch = fake_fetch({raw("official", OLD): market(["a"]), raw("official", NEW): market(["a", "b"])})
        code, out = run_main(["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 0, out)
        state = load_state(self.state)
        self.assertEqual(state["refs"], {"official": NEW, "community": OLD, "changelog": OLD})
        self.assertEqual(state["changelog_version"], "2.1.330")

    def test_record_changelog_needs_through_version(self):
        before = self.write_baseline()
        fetch = fake_fetch({raw("changelog", NEW): changelog("2.1.332", "2.1.331", "2.1.330", "2.1.329")})
        for extra in ([], ["--changelog-through", "9.9.9"], ["--changelog-through", "2.1.329"]):
            with self.subTest(extra=extra):
                code, out = run_main(["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", f"changelog={NEW}", *extra], fetch)
                self.assertEqual(code, 1)
                self.assertEqual(self.state.read_text(encoding="utf-8"), before)
        code, out = run_main(
            ["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", f"changelog={NEW}", "--changelog-through", "2.1.331"], fetch
        )
        self.assertEqual(code, 0, out)
        state = load_state(self.state)
        self.assertEqual((state["refs"]["changelog"], state["changelog_version"]), (NEW, "2.1.331"))

    def test_record_refs_rejects_bad_input(self):
        before = self.write_baseline()
        for spec in ("official=main", "nowhere=" + NEW, "official"):
            with self.subTest(spec=spec):
                code, out = run_main(["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", spec], fake_fetch({}))
                self.assertEqual(code, 1)
                self.assertEqual(self.state.read_text(encoding="utf-8"), before)

    def test_record_keeps_state_when_a_source_fails(self):
        before = self.write_baseline()
        fetch = fake_fetch({raw("official", NEW): market(["a"])})
        code, out = run_main(["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 1)
        self.assertIn("읽지 못했다", out)
        self.assertEqual(self.state.read_text(encoding="utf-8"), before)

    def test_record_refs_without_state_fails(self):
        code, out = run_main(["record", "--state", self.state, "--state-id", research.state_id(self.state), "--refs", f"official={NEW}"], fake_fetch({}))
        self.assertEqual(code, 1)
        self.assertIn("--as-of", out)

    def test_load_state_corrupt_is_error(self):
        self.assertIsNone(load_state(self.state))
        self.state.parent.mkdir(parents=True)
        for text in ("{", json.dumps({"recorded": "2026-12-04"}), json.dumps([])):
            with self.subTest(text=text):
                self.state.write_text(text, encoding="utf-8")
                with self.assertRaises(ResearchError) as caught:
                    load_state(self.state)
                self.assertIn(str(self.state), str(caught.exception))
        self.write_baseline()
        self.assertEqual(load_state(self.state)["changelog_version"], "2.1.330")


class CatalogLookTest(unittest.TestCase):
    def test_catalog_plugin_ids_reads_both_markets(self):
        entries = [
            entry("a", ["docs"], "claude plugin install alpha@claude-plugins-official"),
            entry("b", ["docs"], "claude plugin install beta@claude-community"),
            entry("m", ["docs"]),
        ]
        self.assertEqual(
            catalog_plugin_ids(entries),
            {"alpha@claude-plugins-official": "a", "beta@claude-community": "b"},
        )

    def test_compact_source_trims(self):
        self.assertEqual(compact_source("./plugins/x"), "./plugins/x")
        self.assertEqual(len(compact_source("x" * 500)), 200)
        source = {"source": "git-subdir", "url": "https://github.com/a/b.git", "path": "p" * 300, "sha": OLD, "extra": "z"}
        short = compact_source(source)
        self.assertEqual(set(short), {"source", "url", "path", "sha"})
        self.assertEqual(len(short["path"]), 200)

    def test_watched_changes_lists_fields_rename_and_missing(self):
        old = {"same": plugin("same"), "moved": plugin("moved"), "old-name": plugin("old-name"), "gone": plugin("gone")}
        new = {"same": plugin("same"), "moved": plugin("moved", sha=NEW, version="2"), "new-name": plugin("new-name")}
        ids = {f"{n}@claude-plugins-official": f"e-{n}" for n in ("same", "moved", "old-name", "gone", "fresh")}
        ids["moved@claude-community"] = "other-market"
        found = {c["plugin"]: c for c in watched_changes(old, new, {"old-name": "new-name"}, ids, "claude-plugins-official")}
        self.assertEqual(set(found), {"moved", "old-name", "gone"})
        self.assertEqual(found["moved"], {"plugin": "moved", "entry": "e-moved", "change": "바뀜", "fields": ["source", "version"]})
        self.assertEqual(found["old-name"]["change"], "이름 바뀜")
        self.assertEqual(found["old-name"]["new_name"], "new-name")
        self.assertEqual(found["gone"]["change"], "없어짐")


class ChangelogPageTest(unittest.TestCase):
    TEXT = changelog("2.1.4", "2.1.3", "2.1.2", "2.1.1")

    def test_changelog_page_oldest_first_and_paging(self):
        page = changelog_page(self.TEXT, "2.1.1")
        self.assertEqual(page["versions"], ["2.1.2", "2.1.3", "2.1.4"])
        self.assertLess(page["text"].index("2.1.2"), page["text"].index("2.1.4"))
        self.assertEqual((page["next_after"], page["left"], page["cut"]), (None, 0, False))

        one = len(json.dumps("## 2.1.2\n\n- 2.1.2에서 바뀐 것\n\n", ensure_ascii=False))
        first = changelog_page(self.TEXT, "2.1.1", limit=one + 5)
        self.assertEqual((first["versions"], first["next_after"], first["left"]), (["2.1.2"], "2.1.2", 2))
        second = changelog_page(self.TEXT, "2.1.1", after=first["next_after"], limit=one + 5)
        self.assertEqual(second["versions"], ["2.1.3"])

        big = changelog("2.1.2", "2.1.1").replace("- 2.1.2에서 바뀐 것", "- " + "가" * 500)
        page = changelog_page(big, "2.1.1", limit=100)
        self.assertEqual((page["versions"], page["cut"]), (["2.1.2"], True))
        self.assertLessEqual(len(json.dumps(page["text"], ensure_ascii=False)), 100)

        self.assertEqual(changelog_page(self.TEXT, "2.1.4")["versions"], [])

    def test_changelog_page_unknown_version_is_error(self):
        with self.assertRaises(ResearchError):
            changelog_page(self.TEXT, "9.9.9")
        with self.assertRaises(ResearchError):
            changelog_page(self.TEXT, "2.1.1", after="2.1.0")


class StaleAndRoomTest(unittest.TestCase):
    def test_stale_entries_oldest_first(self):
        today = date(2027, 3, 10)
        entries = [
            entry("new", ["docs"], checked="2027-03-01"),
            entry("old", ["docs"], checked="2026-11-01"),
            entry("older", ["docs"], checked="2026-10-01"),
            entry("edge", ["docs"], checked=(today - timedelta(days=90)).isoformat()),
        ]
        self.assertEqual([e["id"] for e in stale_entries(entries, today)], ["older", "old", "edge"])
        self.assertEqual(stale_entries(entries, today)[0], {"id": "older", "name": "older", "checked": "2026-10-01"})

    def test_room_counts(self):
        entries = [
            entry("a", ["docs", "web"], verdict="recommended"),
            entry("b", ["docs"]),
            entry("r", ["docs"], verdict="rejected"),
        ]
        rows = {r["id"]: r for r in room(entries, CATEGORIES)}
        self.assertEqual(len(rows), len(CATEGORIES))
        docs = rows["docs"]
        self.assertEqual((docs["files"], docs["recommended"], docs["free_files"], docs["free_recommended"]), (3, 1, 9, 2))
        self.assertEqual((rows["web"]["files"], rows["git"]["files"]), (1, 0))


class ChangesTest(unittest.TestCase):
    def git(self, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True, env=env)

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.entries = self.root / "plugins" / "toolkit" / "catalog" / "entries"
        self.entries.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        used = entry("used", ["docs"], verdict="recommended")
        used["tried"] = "써 봄 (2026-12-01)"
        used2 = dict(used, id="used2", name="used2")
        for e in (entry("keep", ["docs"]), entry("change", ["docs"]), entry("drop", ["docs"], verdict="recommended"), used, used2):
            (self.entries / f"{e['id']}.md").write_text(entry_text(e), encoding="utf-8")
        (self.entries.parent / "README.md").write_text("표\n", encoding="utf-8")
        (self.root / "reports").mkdir()
        (self.root / "reports" / "old.md").write_text("지난 보고서\n", encoding="utf-8")
        (self.root / "reports" / "research-2026-12-07.md").write_text("지난 조사 보고서\n", encoding="utf-8")
        (self.root / "reports" / "research-state.json").write_text("{}\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "first")
        self.git("switch", "-q", "-c", "research/2026-12-14")

    def test_changes_lists_added_changed_deleted(self):
        committed = entry("added", ["web"], verdict="recommended")
        (self.entries / "added.md").write_text(entry_text(committed), encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "add")
        (self.entries / "untracked.md").write_text(entry_text(entry("untracked", ["git"])), encoding="utf-8")
        (self.entries / "change.md").write_text(
            entry_text(entry("change", ["docs", "web"], verdict="recommended")), encoding="utf-8"
        )
        (self.entries / "drop.md").unlink()
        text = changes("main", subprocess.run, root=self.root)
        lines = text.splitlines()
        self.assertEqual(len(lines), 4, text)
        self.assertIn("추가: `added`", text)
        self.assertIn("추가: `untracked`", text)
        self.assertIn("지움: `drop`", text)
        [changed] = [line for line in lines if "`change`" in line]
        self.assertIn("고침", changed)
        self.assertIn("watch → recommended", changed)
        self.assertIn("docs → docs, web", changed)

    def test_changes_lists_other_changed_files(self):
        (self.entries.parent / "README.md").write_text("새 표\n", encoding="utf-8")
        (self.entries.parent / "RESEARCH.md").write_text("바꾼 안내\n", encoding="utf-8")
        (self.root / "reports" / "old.md").unlink()
        (self.root / "elsewhere.md").write_text("밖\n", encoding="utf-8")
        text = changes("main", subprocess.run, root=self.root)
        self.assertIn("그 밖에 바뀐 파일: `plugins/toolkit/catalog/README.md` (고침)", text)
        self.assertIn("그 밖에 바뀐 파일: `plugins/toolkit/catalog/RESEARCH.md` (추가)", text)
        self.assertIn("그 밖에 바뀐 파일: `reports/old.md` (지움)", text)
        self.assertNotIn("elsewhere", text)
        self.assertEqual(len(text.splitlines()), 3, text)

    def test_changes_shows_new_report_and_state_as_research_records(self):
        (self.root / "reports" / "research-2026-12-14.md").write_text("보고서\n", encoding="utf-8")
        (self.root / "reports" / "research-2026-12-14-2.md").write_text("둘째 보고서\n", encoding="utf-8")
        (self.root / "reports" / "research-state.json").write_text('{"recorded": "2026-12-14"}\n', encoding="utf-8")
        text = changes("main", subprocess.run, root=self.root)
        self.assertIn("조사 기록: `reports/research-2026-12-14.md` (추가)", text)
        self.assertIn("조사 기록: `reports/research-2026-12-14-2.md` (추가)", text)
        self.assertIn("조사 기록: `reports/research-state.json` (고침)", text)
        self.assertNotIn("그 밖에", text)
        self.assertEqual(len(text.splitlines()), 3, text)

    def test_changes_keeps_unusual_report_changes_as_other_files(self):
        (self.root / "reports" / "research-2026-12-07.md").write_text("지난 보고서를 고침\n", encoding="utf-8")
        (self.root / "reports" / "research-state.json").unlink()
        (self.root / "reports" / "research-notes.md").write_text("메모\n", encoding="utf-8")
        text = changes("main", subprocess.run, root=self.root)
        self.assertIn("그 밖에 바뀐 파일: `reports/research-2026-12-07.md` (고침)", text)
        self.assertIn("그 밖에 바뀐 파일: `reports/research-state.json` (지움)", text)
        self.assertIn("그 밖에 바뀐 파일: `reports/research-notes.md` (추가)", text)
        self.assertNotIn("조사 기록", text)

    def test_changes_warns_on_used_entries(self):
        (self.entries / "used.md").unlink()
        lowered = entry("used2", ["docs"], verdict="watch")
        lowered["tried"] = "써 봄 (2026-12-01)"
        (self.entries / "used2.md").write_text(entry_text(lowered), encoding="utf-8")
        text = changes("main", subprocess.run, root=self.root)
        [deleted] = [l for l in text.splitlines() if "`used`" in l]
        [changed] = [l for l in text.splitlines() if "`used2`" in l]
        for line in (deleted, changed):
            self.assertIn("⚠", line)
            self.assertIn("써 봄 (2026-12-01)", line)
        raised = entry("change", ["docs"], verdict="recommended")
        (self.entries / "change.md").write_text(entry_text(raised), encoding="utf-8")
        [plain] = [l for l in changes("main", subprocess.run, root=self.root).splitlines() if "`change`" in l]
        self.assertNotIn("⚠", plain)

    def test_used_warning_counts_try_to_watch_as_lowering(self):
        tried = "써 봄 (2026-12-01)"
        old = {"verdict": "try", "tried": tried}
        self.assertIn("판단을 낮췄다", _used_warning(old, {"verdict": "watch", "tried": tried}))
        self.assertEqual(_used_warning(old, {"verdict": "recommended", "tried": tried}), "")
        self.assertIn(
            "판단을 낮췄다", _used_warning({"verdict": "recommended", "tried": tried}, {"verdict": "try", "tried": tried})
        )

    def test_changes_with_nothing_and_bad_base(self):
        self.assertEqual(changes("main", subprocess.run, root=self.root), "- 바뀐 설명 파일 없음")
        for base in ("--output=/tmp/x", "no-such-branch"):
            with self.subTest(base=base), self.assertRaises(ResearchError):
                changes(base, subprocess.run, root=self.root)


class CommandTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)
        self.state = self.dir / "research-state.json"
        self.state.write_text(json.dumps({
            "recorded": "2026-12-04",
            "refs": {"official": OLD, "community": OLD, "changelog": OLD},
            "changelog_version": "2.1.330",
            "backlog": {"official": [], "community": []},
        }), encoding="utf-8")

    def pages(self, official_old, official_new, community_old, community_new, log=None):
        log = log or changelog("2.1.332", "2.1.331", "2.1.330")
        return {
            commits("official"): json.dumps([{"sha": NEW}]),
            commits("community"): json.dumps([{"sha": NEW}]),
            commits("changelog"): json.dumps([{"sha": NEW}]),
            raw("official", OLD): official_old, raw("official", NEW): official_new,
            raw("community", OLD): community_old, raw("community", NEW): community_new,
            raw("changelog", NEW): log,
        }

    def scan(self, pages, entries=()):
        folder = write_catalog(self.dir / "catalog", list(entries))
        return run_main(["scan", "--state", self.state, "--catalog", folder], fake_fetch(pages))

    def watched(self, count, **name):
        return [
            entry(f"w{i:02d}", [CATEGORIES[i % len(CATEGORIES)]["id"]], f"claude plugin install w{i:02d}@claude-plugins-official", **name)
            for i in range(count)
        ]

    def test_scan_cli_caps_output(self):
        watched = [f"w{i:02d}" for i in range(35)]
        official_old = market([], plugins=[plugin(n) for n in watched])
        official_new = market([f"n{i:02d}" for i in range(60)], plugins=[plugin(n, sha=NEW) for n in watched])
        community_new = market([f"c{i:03d}" for i in range(500)], source="community", description="가" * 6000)
        pages = self.pages(official_old, official_new, market([], source="community"), community_new)
        code, out = self.scan(pages, self.watched(35))
        self.assertEqual(code, 0, out)
        self.assertLess(len(out), 30000)
        result = json.loads(out)
        self.assertEqual(result["refs"], {"official": NEW, "community": NEW, "changelog": NEW})
        self.assertEqual(result["baseline_refs"]["official"], OLD)
        self.assertEqual(result["state_id"], research.state_id(self.state))
        self.assertEqual((result["official"]["total"], len(result["official"]["new"])), (60, SHOWN))
        self.assertEqual((result["community"]["total"], len(result["community"]["new"])), (500, SHOWN))
        self.assertEqual(result["official"]["new"][0]["name"], "n00")
        self.assertFalse(result["official"]["new"][0]["in_catalog"])
        self.assertEqual((result["watched_changes"]["total"], len(result["watched_changes"]["shown"])), (35, 30))
        self.assertEqual(result["changelog"], {"since": "2.1.330", "new_versions": 2})
        self.assertEqual(len(result["room"]), len(CATEGORIES))

    def test_scan_cli_worst_case_fits(self):
        many = [f"f{i}" for i in range(12)]
        watched = [f"w{i:02d}" for i in range(35)]
        def long(n, sha):
            return plugin(n, sha=sha, **{f: f"{f}-{sha}" for f in many})
        official_old = market([], plugins=[long(n, OLD) for n in watched])
        official_new = market([], plugins=[long(n, NEW) for n in watched] + [
            plugin(f"{i:02d}" + "n" * 62, description="x" * 6000, category="c" * 80) for i in range(60)
        ])
        community_new = market([f"{i:03d}" + "c" * 61 for i in range(500)], source="community", description="\"" * 3000)
        pages = self.pages(official_old, official_new, market([], source="community"), community_new)
        code, out = self.scan(pages, self.watched(35))
        self.assertEqual(code, 0, out)
        self.assertLess(len(out), 30000)
        result = json.loads(out)
        self.assertEqual(len(result["official"]["new"]), SHOWN)
        self.assertEqual(len(result["community"]["new"]), SHOWN)
        self.assertEqual(len(result["official"]["new"][0]["name"]), 64)

    def test_scan_cli_survives_one_failed_source(self):
        pages = self.pages(market(["w00"]), market(["w00", "n1"]), market(["c1"]), market(["c1", "c2"], source="community"))
        del pages[raw("community", OLD)]
        code, out = self.scan(pages, [entry("x", ["docs"], "claude plugin install c1@claude-community")])
        self.assertEqual(code, 0, out)
        result = json.loads(out)
        self.assertEqual(len(result["warnings"]), 1)
        self.assertIn("community", result["warnings"][0])
        self.assertNotIn("community", result["refs"])
        self.assertEqual(result["community"], {"total": 0, "new": []})
        self.assertEqual(result["watched_changes"]["total"], 0)
        self.assertEqual([n["name"] for n in result["official"]["new"]], ["n1"])

    def test_scan_cli_without_state_fails(self):
        self.state.unlink()
        code, out = self.scan({})
        self.assertEqual(code, 1)
        self.assertIn("record --as-of", out)

    def test_changelog_cli_fits(self):
        versions = [f"3.0.{i}" for i in range(300, 0, -1)] + ["2.1.330"]
        log = "# Changelog\n\n" + "".join(f"## {v}\n\n" + "- 바뀐 것 \"따옴표\"\n" * 20 + "\n" for v in versions)
        fetch = fake_fetch({raw("changelog", NEW): log})
        code, out = run_main(["changelog", "--state", self.state, "--ref", NEW], fetch)
        self.assertEqual(code, 0, out)
        self.assertLess(len(out), 30000)
        page = json.loads(out)
        self.assertEqual(page["versions"][0], "3.0.1")
        self.assertGreater(page["left"], 0)
        code, out = run_main(["changelog", "--state", self.state, "--ref", NEW, "--after", page["next_after"]], fetch)
        self.assertEqual(json.loads(out)["versions"][0], f"3.0.{len(page['versions']) + 1}")

    def test_plugins_cli_shows_details_and_limits_names(self):
        big = plugin("big", description="x" * 6000, lspServers={"a": {"command": "y" * 900}})
        fetch = fake_fetch({raw("official", NEW): market(["small"], plugins=[big])})
        code, out = run_main(["plugins", "--market", "official", "--ref", NEW, "--names", "big,small,none"], fetch)
        self.assertEqual(code, 0, out)
        found = {p["name"]: p for p in json.loads(out)["plugins"]}
        self.assertTrue(found["big"]["found"])
        self.assertLessEqual(len(found["big"]["fields"]["description"]), 300)
        self.assertEqual(found["big"]["fields"]["source"]["sha"], OLD)
        self.assertIsInstance(found["big"]["fields"]["lspServers"], str)
        self.assertFalse(found["none"]["found"])
        for names in ("", "a,b,c,d,e,f"):
            with self.subTest(names=names):
                code, out = run_main(["plugins", "--market", "official", "--ref", NEW, "--names", names], fetch)
                self.assertEqual(code, 1)
        code, out = run_main(["plugins", "--market", "official", "--ref", "main", "--names", "a"], fetch)
        self.assertEqual(code, 1)

if __name__ == "__main__":
    unittest.main()
