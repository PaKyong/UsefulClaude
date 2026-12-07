#!/usr/bin/env python3
"""자동 조사 명령(/research)이 부르는 스크립트. 판단이 필요 없는 일만 한다.

- record: 어디까지 봤는지(기준)를 기준 파일에 적는다

정해진 세 곳(공식 플러그인 목록, 커뮤니티 플러그인 목록, 클로드 코드 바뀐 기록)을 GitHub에서 받는다.
받는 주소는 아래 두 곳뿐이고, 받은 것은 JSON이나 글로 읽기만 한다. 파이썬 기본 기능만 쓴다.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

SOURCES = {
    "official": ("anthropics/claude-plugins-official", ".claude-plugin/marketplace.json"),
    "community": ("anthropics/claude-plugins-community", ".claude-plugin/marketplace.json"),
    "changelog": ("anthropics/claude-code", "CHANGELOG.md"),
}
MARKETS = ("official", "community")
SHOWN = 30
HOSTS = ("https://raw.githubusercontent.com/", "https://api.github.com/")
SHA = re.compile(r"^[0-9a-f]{40}$")
VERSION_LINE = re.compile(r"^## (\S+)[ \t]*$", re.M)
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FIRST_RUN = "처음 한 번 `research.py record --as-of <날짜> --state <경로>`로 기준을 만든다"


class ResearchError(Exception):
    """사람에게 그대로 보여 줄 문구를 담는다."""


def fetch_text(url: str, opener=urllib.request.urlopen) -> str:
    """정해진 GitHub 두 곳에서만 글을 받는다. 다른 곳으로 넘겨져도 받지 않는다."""
    if not url.startswith(HOSTS):
        raise ResearchError(f"정해진 GitHub 주소가 아니라 받지 않는다: {url}")
    request = urllib.request.Request(url)
    try:
        with opener(request, timeout=30) as response:
            final = response.geturl()
            if not final.startswith(HOSTS):
                raise ResearchError(f"{url}가 다른 곳({final})으로 넘겨져서 받지 않았다")
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        hint = ""
        if error.code in (403, 429):
            hint = " GitHub API 한도(로그인 없이 한 시간 60번)일 수 있다. 한 시간 뒤 다시 한다"
        raise ResearchError(f"{url}를 읽지 못했다: HTTP {error.code}.{hint}") from None
    except (urllib.error.URLError, OSError, UnicodeDecodeError, ValueError) as error:
        raise ResearchError(f"{url}를 읽지 못했다: {error}") from None


def check_ref(ref: str) -> str:
    """판(커밋) 이름이 16진수 40자인지 본다. 주소에 그대로 넣으므로 다른 글은 받지 않는다."""
    if not isinstance(ref, str) or not SHA.match(ref):
        raise ResearchError(f"판(커밋) 이름은 16진수 40자여야 한다: {ref}")
    return ref


def resolve_ref(source: str, as_of: str | None, fetch) -> str:
    """그 곳의 파일을 마지막으로 바꾼 커밋. as_of를 주면 그날 0시(UTC) 전까지의 마지막 커밋."""
    repo, path = SOURCES[source]
    url = f"https://api.github.com/repos/{repo}/commits?path={urllib.parse.quote(path, safe='/')}&per_page=1"
    if as_of:
        url += f"&until={as_of}T00:00:00Z"
    try:
        data = json.loads(fetch(url))
        sha = data[0]["sha"]
    except (json.JSONDecodeError, IndexError, KeyError, TypeError):
        raise ResearchError(f"{source}: {as_of or '지금'} 기준의 커밋을 찾지 못했다 ({url})") from None
    return check_ref(sha)


def read_source(source: str, ref: str, fetch) -> str:
    repo, path = SOURCES[source]
    return fetch(f"https://raw.githubusercontent.com/{repo}/{check_ref(ref)}/{path}")


def parse_marketplace(text: str) -> tuple[str, dict[str, dict], dict]:
    """(목록 이름, {플러그인 이름: 플러그인}, 이름 바뀜 표). 이름이 없는 이상한 원소는 건너뛴다."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ResearchError(f"플러그인 목록 JSON이 깨졌다: {error}") from None
    if not isinstance(data, dict) or not isinstance(data.get("plugins"), list):
        raise ResearchError("플러그인 목록에 plugins 목록이 없다")
    plugins = {}
    for plugin in data["plugins"]:
        if isinstance(plugin, dict) and isinstance(plugin.get("name"), str) and plugin["name"]:
            plugins[plugin["name"]] = plugin
    renames = data.get("renames") if isinstance(data.get("renames"), dict) else {}
    name = data.get("name") if isinstance(data.get("name"), str) else ""
    return name, plugins, renames


def changelog_versions(text: str) -> list[str]:
    """`## <판>` 줄의 판 번호를 적힌 순서대로(맨 위가 최신)."""
    return VERSION_LINE.findall(text)


def new_names(old: dict, new: dict, renames: dict, backlog: list[str]) -> list[str]:
    """지난번에 남긴 것(새 판에 아직 있는 것) 먼저, 그다음 새로 생긴 이름. 각각 이름순.

    남긴 것을 앞에 두어야 새것이 많이 쏟아지는 주에도 남긴 것이 계속 밀리지 않는다.
    지난 판의 이름이 바뀐 것은 새것으로 치지 않는다.
    """
    renamed_to = {to for frm, to in renames.items() if isinstance(to, str) and frm in old}
    kept = sorted({n for n in backlog if n in new})
    fresh = sorted(n for n in new if n not in old and n not in renamed_to and n not in kept)
    return kept + fresh


def split_shown(names: list[str]) -> tuple[list[str], list[str]]:
    return names[:SHOWN], names[SHOWN:]


def _valid_state(data) -> bool:
    if not isinstance(data, dict) or not isinstance(data.get("recorded"), str):
        return False
    refs = data.get("refs")
    if not isinstance(refs, dict) or set(refs) != set(SOURCES):
        return False
    if not all(isinstance(r, str) and SHA.match(r) for r in refs.values()):
        return False
    if not isinstance(data.get("changelog_version"), str):
        return False
    backlog = data.get("backlog")
    return (
        isinstance(backlog, dict)
        and set(backlog) == set(MARKETS)
        and all(isinstance(v, list) and all(isinstance(n, str) for n in v) for v in backlog.values())
    )


def load_state(path: Path) -> dict | None:
    """기준 파일. 없으면 None. 깨졌거나 꼴이 다르면 ResearchError."""
    path = Path(path)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        data = None
    if not _valid_state(data):
        raise ResearchError(f"기준 파일을 읽지 못했다(깨졌거나 꼴이 다르다): {path}. 지우거나 고친 뒤 다시 한다")
    return data


def save_state(path: Path, state: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(state, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _parse_refs(spec: str) -> dict[str, str]:
    refs = {}
    for part in (p.strip() for p in spec.split(",") if p.strip()):
        source, sep, ref = part.partition("=")
        if not sep or source not in SOURCES:
            raise ResearchError(f"--refs는 곳=커밋 꼴로 준다(곳: {', '.join(SOURCES)}): {part}")
        refs[source] = check_ref(ref)
    if not refs:
        raise ResearchError("--refs가 비었다")
    return refs


def record_baseline(path: Path, as_of: str, fetch) -> dict:
    """처음 한 번: as_of 날짜의 세 곳을 기준으로 적는다."""
    if Path(path).exists():
        raise ResearchError(f"기준 파일이 이미 있다: {path}. --as-of는 처음 한 번만 쓴다")
    try:
        if not DATE_PATTERN.match(as_of):
            raise ValueError
        date.fromisoformat(as_of)
    except ValueError:
        raise ResearchError(f"--as-of는 YYYY-MM-DD 꼴의 날짜여야 한다: {as_of}") from None
    refs = {source: resolve_ref(source, as_of, fetch) for source in SOURCES}
    versions = changelog_versions(read_source("changelog", refs["changelog"], fetch))
    if not versions:
        raise ResearchError("바뀐 기록에서 판 번호(## 줄)를 찾지 못했다")
    state = {
        "recorded": as_of,
        "refs": refs,
        "changelog_version": versions[0],
        "backlog": {market: [] for market in MARKETS},
    }
    save_state(path, state)
    return state


def record_refs(path: Path, refs: dict[str, str], through: str | None, fetch, today: str) -> dict:
    """scan이 본 판으로 기준을 옮긴다. 보여 준 것만 본 것으로 치고, 나머지는 남긴다."""
    state = load_state(path)
    if state is None:
        raise ResearchError(f"기준 파일이 없다: {path}. {FIRST_RUN}")
    if "changelog" in refs and not through:
        raise ResearchError("changelog 판을 주면 --changelog-through(마지막으로 읽은 판)도 준다")
    if "changelog" not in refs and through:
        raise ResearchError("--changelog-through는 changelog 판과 같이 준다")
    updated = json.loads(json.dumps(state))
    for market in MARKETS:
        if market not in refs:
            continue
        _, old, _ = parse_marketplace(read_source(market, state["refs"][market], fetch))
        _, new, renames = parse_marketplace(read_source(market, refs[market], fetch))
        _, rest = split_shown(new_names(old, new, renames, state["backlog"][market]))
        updated["backlog"][market] = rest
        updated["refs"][market] = refs[market]
    if "changelog" in refs:
        versions = changelog_versions(read_source("changelog", refs["changelog"], fetch))
        baseline = state["changelog_version"]
        if through not in versions:
            raise ResearchError(f"{through} 판이 그 바뀐 기록에 없다")
        if baseline not in versions:
            raise ResearchError(f"기준 판 {baseline}이 그 바뀐 기록에 없다")
        if versions.index(through) > versions.index(baseline):
            raise ResearchError(f"{through}는 기준 판 {baseline}보다 옛 판이다")
        updated["refs"]["changelog"] = refs["changelog"]
        updated["changelog_version"] = through
    updated["recorded"] = today
    save_state(path, updated)
    return updated


def _print(data) -> None:
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main(argv: list[str] | None = None, fetch=fetch_text, runner=subprocess.run) -> int:
    parser = argparse.ArgumentParser(description="자동 조사의 원본 받기와 기준 기록")
    commands = parser.add_subparsers(dest="command", required=True)

    write = commands.add_parser("record", help="어디까지 봤는지 기준 파일에 적는다")
    write.add_argument("--state", type=Path, required=True, help="기준 파일")
    how = write.add_mutually_exclusive_group(required=True)
    how.add_argument("--as-of", help="처음 한 번: 이 날짜(YYYY-MM-DD)의 세 곳을 기준으로")
    how.add_argument("--refs", help="scan이 본 판: 곳=커밋[,곳=커밋…]")
    write.add_argument("--changelog-through", help="바뀐 기록에서 마지막으로 읽은 판")

    args = parser.parse_args(argv)
    try:
        if args.command == "record":
            if args.as_of is not None:
                if args.changelog_through:
                    raise ResearchError("--changelog-through는 --refs와 같이 준다")
                state = record_baseline(args.state, args.as_of, fetch)
            else:
                refs = _parse_refs(args.refs)
                state = record_refs(args.state, refs, args.changelog_through, fetch, date.today().isoformat())
            _print({
                "written": str(args.state),
                "refs": state["refs"],
                "changelog_version": state["changelog_version"],
                "backlog": {market: len(state["backlog"][market]) for market in MARKETS},
            })
        return 0
    except ResearchError as error:
        print(error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
