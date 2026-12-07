import contextlib
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins" / "toolkit" / "scripts"))

import research  # noqa: E402
from research import (  # noqa: E402
    SHOWN,
    SOURCES,
    ResearchError,
    changelog_versions,
    check_ref,
    fetch_text,
    load_state,
    new_names,
    parse_marketplace,
    resolve_ref,
    split_shown,
)

OLD, NEW, NEWER = "a" * 40, "b" * 40, "c" * 40
MARKET_NAMES = {"official": "claude-plugins-official", "community": "claude-community"}


def raw(source, ref):
    repo, path = SOURCES[source]
    return f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"


def commits(source, as_of=None):
    repo, path = SOURCES[source]
    url = f"https://api.github.com/repos/{repo}/commits?path={path}&per_page=1"
    return url + (f"&until={as_of}T00:00:00Z" if as_of else "")


def market(names, renames=None, source="official", description="설명"):
    plugins = [
        {"name": n, "description": f"{n} {description}", "category": "development",
         "homepage": f"https://example.com/{n}", "source": {"source": "url", "url": f"https://github.com/x/{n}.git", "sha": OLD}}
        for n in names
    ]
    return json.dumps({"name": MARKET_NAMES[source], "renames": renames or {}, "plugins": plugins})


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
        code, out = run_main(["record", "--state", self.state, "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 0, out)
        state = load_state(self.state)
        self.assertEqual(state["refs"]["official"], NEW)
        self.assertEqual(state["backlog"]["official"], names[SHOWN:])
        self.assertEqual(state["recorded"], date.today().isoformat())
        self.assertEqual(json.loads(out)["backlog"], {"official": 15, "community": 0})
        _, plugins, renames = parse_marketplace(market(names))
        self.assertEqual(new_names(plugins, plugins, renames, state["backlog"]["official"]), names[SHOWN:])

    def test_record_refs_partial_keeps_other_sources(self):
        self.write_baseline()
        fetch = fake_fetch({raw("official", OLD): market(["a"]), raw("official", NEW): market(["a", "b"])})
        code, out = run_main(["record", "--state", self.state, "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 0, out)
        state = load_state(self.state)
        self.assertEqual(state["refs"], {"official": NEW, "community": OLD, "changelog": OLD})
        self.assertEqual(state["changelog_version"], "2.1.330")

    def test_record_changelog_needs_through_version(self):
        before = self.write_baseline()
        fetch = fake_fetch({raw("changelog", NEW): changelog("2.1.332", "2.1.331", "2.1.330", "2.1.329")})
        for extra in ([], ["--changelog-through", "9.9.9"], ["--changelog-through", "2.1.329"]):
            with self.subTest(extra=extra):
                code, out = run_main(["record", "--state", self.state, "--refs", f"changelog={NEW}", *extra], fetch)
                self.assertEqual(code, 1)
                self.assertEqual(self.state.read_text(encoding="utf-8"), before)
        code, out = run_main(
            ["record", "--state", self.state, "--refs", f"changelog={NEW}", "--changelog-through", "2.1.331"], fetch
        )
        self.assertEqual(code, 0, out)
        state = load_state(self.state)
        self.assertEqual((state["refs"]["changelog"], state["changelog_version"]), (NEW, "2.1.331"))

    def test_record_refs_rejects_bad_input(self):
        before = self.write_baseline()
        for spec in ("official=main", "nowhere=" + NEW, "official"):
            with self.subTest(spec=spec):
                code, out = run_main(["record", "--state", self.state, "--refs", spec], fake_fetch({}))
                self.assertEqual(code, 1)
                self.assertEqual(self.state.read_text(encoding="utf-8"), before)

    def test_record_keeps_state_when_a_source_fails(self):
        before = self.write_baseline()
        fetch = fake_fetch({raw("official", NEW): market(["a"])})
        code, out = run_main(["record", "--state", self.state, "--refs", f"official={NEW}"], fetch)
        self.assertEqual(code, 1)
        self.assertIn("읽지 못했다", out)
        self.assertEqual(self.state.read_text(encoding="utf-8"), before)

    def test_record_refs_without_state_fails(self):
        code, out = run_main(["record", "--state", self.state, "--refs", f"official={NEW}"], fake_fetch({}))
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


if __name__ == "__main__":
    unittest.main()
