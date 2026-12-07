#!/usr/bin/env python3
"""자동 조사 명령(/research)이 부르는 스크립트. 판단이 필요 없는 일만 한다.

- scan:      지난번 기준 뒤로 새로 나오거나 바뀐 것을 짧게 찍는다(읽기만 함)
- changelog: 바뀐 기록을 기준 판 다음부터 옛것 먼저 한 쪽씩 찍는다(읽기만 함)
- plugins:   고른 플러그인 몇 개의 자세한 항목(저장소, 커밋 등)을 찍는다(읽기만 함)
- changes:   이 브랜치에서 바뀐 설명 파일을 git diff로 뽑는다(읽기만 함)
- record:    어디까지 봤는지(기준)를 기준 파일에 적는다

정해진 세 곳(공식 플러그인 목록, 커뮤니티 플러그인 목록, 클로드 코드 바뀐 기록)을 GitHub에서 받는다.
받는 주소는 아래 두 곳뿐이고, 받은 것은 JSON이나 글로 읽기만 한다. 파이썬 기본 기능만 쓴다.
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import catalog
import setup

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
CATALOG_DIR = Path(__file__).resolve().parent.parent / "catalog"
ENTRIES_PATH = "plugins/toolkit/catalog/entries"
MARKET_NAMES = {"official": "claude-plugins-official", "community": "claude-community"}
COMPACT_KEYS = ("source", "url", "repo", "path", "ref", "sha")
BASE_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")
OTHER_PATHS = ("plugins/toolkit/catalog", "reports")
# 조사 명령이 스스로 쓰는 파일: 새 보고서(추가)와 기준 파일(고침). 그 밖의 바뀜은 "그 밖에"로 남긴다
RECORD_REPORT = re.compile(r"reports/research-\d{4}-\d{2}-\d{2}(?:-\d+)?\.md")
RECORD_STATE = "reports/research-state.json"
STATUS_WORDS = {"A": "추가", "D": "지움"}
VERDICT_RANK = {"rejected": 0, "watch": 1, "recommended": 2}
UNTRIED = "조사만 함"
SCAN_LIMIT = 29000   # 명령 결과가 대화에 그대로 실리는 한도(3만 자) 아래
PAGE_LIMIT = 20000   # 바뀐 기록 한 쪽
WATCHED_SHOWN = 30
STALE_SHOWN = 3
STALE_DAYS = 90
FIELD_NAMES = 8      # 바뀐 칸 이름은 8개까지, 나머지는 개수만
DETAIL_NAMES = 5     # plugins 한 번에 볼 플러그인 수
DETAIL_KEYS = 12
DETAIL_CUT = 300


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
    except (urllib.error.URLError, http.client.HTTPException, OSError, UnicodeDecodeError, ValueError) as error:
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


def state_id(path: Path) -> str:
    """기준 파일 내용의 짧은 지문. scan이 알려 주고 record가 맞춰 본다(같은 기록을 두 번 적지 않게)."""
    path = Path(path)
    if not path.exists():
        return "없음"
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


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


def record_refs(path: Path, refs: dict[str, str], through: str | None, fetch, today: str, seen: str) -> dict:
    """scan이 본 판으로 기준을 옮긴다. 보여 준 것만 본 것으로 치고, 나머지는 남긴다.

    seen은 scan이 준 state_id다. 그 뒤로 기준 파일이 바뀌었으면(이미 한 번 적었으면) 적지 않는다.
    같은 판으로 두 번 적으면 남겨 둔 것 중 보여 주지 않은 30개를 또 본 것으로 치게 되기 때문이다.
    """
    state = load_state(path)
    if state is None:
        raise ResearchError(f"기준 파일이 없다: {path}. {FIRST_RUN}")
    if seen != state_id(path):
        raise ResearchError(
            "기준 파일이 scan 뒤로 바뀌었다(이미 적었을 수 있다). 다시 적지 않는다. 더 적을 것이 있으면 scan부터 다시 한다"
        )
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


def _cut(value, limit: int) -> str:
    """글로 바꿔 limit자까지. 넘치면 끝을 …로."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _cost(value) -> int:
    """JSON으로 찍었을 때의 글자 수(따옴표, 줄바꿈이 늘어난다)."""
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")))


def catalog_plugin_ids(entries: list[dict]) -> dict[str, str]:
    """{이름@목록이름: 설명 파일 id}. install에 플러그인 id가 있는 것만."""
    ids = {}
    for e in entries:
        pid = setup.plugin_id(e.get("install") or "")
        if pid:
            ids[pid] = e["id"]
    return ids


def compact_source(source) -> str | dict:
    """플러그인이 어디서 받아지는지(저장소, 경로, 커밋)만 짧게."""
    if isinstance(source, dict):
        return {key: _cut(str(source[key]), 200) for key in COMPACT_KEYS if key in source}
    return _cut(source if isinstance(source, str) else str(source), 200)


def _changed_fields(old: dict, new: dict) -> list[str]:
    keys = sorted(set(old) | set(new))
    changed = [_cut(key, 24) for key in keys if old.get(key) != new.get(key)]
    if len(changed) > FIELD_NAMES:
        return changed[:FIELD_NAMES] + [f"외 {len(changed) - FIELD_NAMES}개"]
    return changed


def watched_changes(old: dict, new: dict, renames: dict, catalog_ids: dict[str, str], market: str) -> list[dict]:
    """목록에 든 플러그인 중 지난 판과 달라진 것. 칸의 값은 plugins 명령으로 두 판을 견주어 본다."""
    found = []
    for pid, entry_id in sorted(catalog_ids.items()):
        name, _, where = pid.partition("@")
        if where != market or name not in old:
            continue
        if name in new:
            fields = _changed_fields(old[name], new[name])
            if fields:
                found.append({"plugin": name, "entry": entry_id, "change": "바뀜", "fields": fields})
            continue
        to = renames.get(name)
        if isinstance(to, str) and to in new:
            found.append({
                "plugin": name, "entry": entry_id, "change": "이름 바뀜", "new_name": _cut(to, 60),
                "fields": _changed_fields(old[name], new[to]),
            })
        else:
            found.append({"plugin": name, "entry": entry_id, "change": "없어짐", "fields": []})
    return found


def _sections(text: str) -> list[tuple[str, str]]:
    matches = list(VERSION_LINE.finditer(text))
    return [
        (m.group(1), text[m.start(): matches[i + 1].start() if i + 1 < len(matches) else len(text)])
        for i, m in enumerate(matches)
    ]


def _shrink(text: str, limit: int) -> str:
    text = text[:limit]
    while _cost(text) > limit:
        text = text[: int(len(text) * 0.9)]
    return text


def changelog_page(text: str, since: str, after: str | None = None, limit: int = PAGE_LIMIT) -> dict:
    """since보다 새 판을 옛것부터 한 판씩 통째로, limit(JSON 글자 수)까지. after를 주면 그 다음 판부터."""
    sections = _sections(text)
    versions = [v for v, _ in sections]
    if since not in versions:
        raise ResearchError(f"기준 판 {since}이 바뀐 기록에 없다")
    newer = sections[: versions.index(since)][::-1]
    if after is not None:
        names = [v for v, _ in newer]
        if after not in names:
            raise ResearchError(f"{after} 판이 기준 판 {since} 뒤의 기록에 없다")
        newer = newer[names.index(after) + 1:]
    taken: list[tuple[str, str]] = []
    used, cut = 0, False
    for version, body in newer:
        cost = _cost(body)
        if used + cost > limit:
            if not taken:
                taken.append((version, _shrink(body, limit)))
                cut = True
            break
        taken.append((version, body))
        used += cost
    left = len(newer) - len(taken)
    return {
        "since": since,
        "versions": [v for v, _ in taken],
        "text": "".join(body for _, body in taken),
        "cut": cut,
        "next_after": taken[-1][0] if taken and left else None,
        "left": left,
    }


def stale_entries(entries: list[dict], today: date, days: int = STALE_DAYS) -> list[dict]:
    """확인한 날로부터 days일이 지난 설명 파일. 오래된 것 먼저."""
    rows = []
    for e in entries:
        try:
            checked = date.fromisoformat(e.get("checked") or "")
        except ValueError:
            continue
        if (today - checked).days >= days:
            rows.append({"id": e["id"], "name": e.get("name"), "checked": e["checked"]})
    return sorted(rows, key=lambda r: (r["checked"], r["id"]))


def room(entries: list[dict], categories: list[dict]) -> list[dict]:
    """분야마다 남은 자리. 세는 법은 catalog.check_caps와 같다(비추천도, 여러 분야에 걸친 것은 분야마다)."""
    rows = []
    for c in categories:
        tagged = [e for e in entries if isinstance(e.get("categories"), list) and c["id"] in e["categories"]]
        recommended = sum(1 for e in tagged if e.get("verdict") == "recommended")
        rows.append({
            "id": c["id"], "name": c["name"], "files": len(tagged), "recommended": recommended,
            "free_files": catalog.MAX_PER_CATEGORY - len(tagged),
            "free_recommended": catalog.MAX_RECOMMENDED - recommended,
        })
    return rows


def _show(value) -> str:
    if value is None:
        return "없음"
    if isinstance(value, list):
        return ", ".join(value)
    return str(value)


def _used(entry: dict) -> bool:
    tried = entry.get("tried")
    return isinstance(tried, str) and bool(tried) and tried != UNTRIED


def _used_warning(old: dict, new: dict | None) -> str:
    """써 본 기록이 있는 설명 파일을 지우거나, 판단을 낮추거나, 써 본 기록을 바꿨으면 눈에 띄게 알린다."""
    if not _used(old):
        return ""
    tried = old["tried"]
    if new is None:
        return f" ⚠ 써 본 기록이 있는 설명 파일을 지웠다(tried: {tried}). 지우지 않는 규칙이다"
    problems = []
    if VERDICT_RANK.get(new.get("verdict"), -1) < VERDICT_RANK.get(old.get("verdict"), -1):
        problems.append("판단을 낮췄다")
    if new.get("tried") != tried:
        problems.append("써 본 기록(tried)을 바꿨다")
    if not problems:
        return ""
    return f" ⚠ 써 본 기록이 있는 설명 파일의 {', '.join(problems)}(tried: {tried}). 제안만 하는 규칙이다"


def changes(base: str, runner, root: Path = Path(".")) -> str:
    """base와 지금 작업 폴더(커밋 안 한 것, 새 파일 포함)의 차이를 마크다운 줄로.

    설명 파일은 추가/고침/지움과 verdict·install·categories의 옛 값 → 새 값을, 목록 폴더와 reports/의
    다른 파일은 경로만 적는다. 조사 커밋에 들어갈 수 있는 것을 사람이 빠짐없이 보게 하려는 것이다.
    조사 명령이 스스로 쓰는 새 보고서와 기준 파일은 "조사 기록"으로 따로 적는다.
    """
    if not BASE_PATTERN.match(base):
        raise ResearchError(f"--base로 쓸 수 없는 이름: {base}")

    def git(*args: str) -> str:
        try:
            result = runner(["git", *args], cwd=root, capture_output=True, text=True)
        except OSError as error:
            raise ResearchError(f"git을 실행하지 못했다: {error}") from None
        if result.returncode != 0:
            raise ResearchError(f"git {args[0]}이 실패했다: {result.stderr.strip()}")
        return result.stdout

    found = []
    for line in git("diff", "--no-renames", "--name-status", base, "--", *OTHER_PATHS).splitlines():
        status, _, path = line.partition("\t")
        if path:
            found.append((status[:1], path))
    found += [("A", path) for path in git("ls-files", "--others", "--exclude-standard", "--", *OTHER_PATHS).splitlines()]

    def is_entry(path: str) -> bool:
        return path.startswith(ENTRIES_PATH + "/") and path.endswith(".md")

    def is_record(status: str, path: str) -> bool:
        return (status == "A" and bool(RECORD_REPORT.fullmatch(path))) or (status == "M" and path == RECORD_STATE)

    rows = sorted((r for r in found if is_entry(r[1])), key=lambda r: Path(r[1]).stem)
    records = sorted((r for r in found if not is_entry(r[1]) and is_record(*r)), key=lambda r: r[1])
    others = sorted((r for r in found if not is_entry(r[1]) and not is_record(*r)), key=lambda r: r[1])

    lines = []
    for status, path in rows:
        entry_id = Path(path).stem
        try:
            if status == "A":
                new = catalog.parse_entry(Path(root) / path)
                lines.append(f"- 추가: `{entry_id}` ({_show(new.get('verdict'))}, 분야 {_show(new.get('categories'))})")
            elif status == "D":
                old = catalog.parse_entry_text(git("show", f"{base}:{path}"), Path(path))
                lines.append(f"- 지움: `{entry_id}` (지우기 전 {_show(old.get('verdict'))}){_used_warning(old, None)}")
            else:
                old = catalog.parse_entry_text(git("show", f"{base}:{path}"), Path(path))
                new = catalog.parse_entry(Path(root) / path)
                diffs = [
                    f"{key}: {_show(old.get(key))} → {_show(new.get(key))}"
                    for key in ("verdict", "install", "categories")
                    if _show(old.get(key)) != _show(new.get(key))
                ]
                detail = " / ".join(diffs) if diffs else "verdict·install·categories는 그대로"
                lines.append(f"- 고침: `{entry_id}` — {detail}{_used_warning(old, new)}")
        except (catalog.EntryError, OSError, UnicodeDecodeError) as error:
            lines.append(f"- {status}: `{entry_id}` (읽지 못함: {error})")
    lines += [f"- 그 밖에 바뀐 파일: `{path}` ({STATUS_WORDS.get(status, '고침')})" for status, path in others]
    lines += [f"- 조사 기록: `{path}` ({STATUS_WORDS.get(status, '고침')})" for status, path in records]
    return "\n".join(lines) if lines else "- 바뀐 설명 파일 없음"


def _new_item(plugin: dict, in_catalog: bool) -> dict:
    category = plugin.get("category")
    return {
        "name": _cut(plugin["name"], 100),
        "description": _cut(plugin.get("description") or "", 100),
        "category": None if category is None else _cut(category, 30),
        "in_catalog": in_catalog,
    }


def _fit(result: dict) -> None:
    """그래도 길면 단계별로 줄이고, 줄였다고 알린다. 새 플러그인 이름(기준 기록과 맞물림)은 빼지 않는다."""
    def items():
        return [item for market in MARKETS for item in result[market]["new"]]

    def shorter():
        for item in items():
            item["description"] = _cut(item["description"], 40)

    def fewer():
        result["watched_changes"]["shown"] = result["watched_changes"]["shown"][:15]

    def no_description():
        for item in items():
            item["description"] = ""

    def no_fields():
        for change in result["watched_changes"]["shown"]:
            change["fields"] = []

    done = []
    for label, step in (("한 줄 설명을 40자로", shorter), ("이미 쓰는 것의 바뀜을 15개로", fewer),
                        ("한 줄 설명을 뺌", no_description), ("바뀐 칸 이름을 뺌", no_fields)):
        if _cost(result) <= SCAN_LIMIT:
            break
        step()
        done.append(label)
    if done:
        result["warnings"].append(f"출력이 길어 줄였다({', '.join(done)}). 자세한 것은 research.py plugins로 본다")


def scan(state_path: Path, catalog_dir: Path, fetch, today: date) -> dict:
    state = load_state(state_path)
    if state is None:
        raise ResearchError(f"기준 파일이 없다: {state_path}. {FIRST_RUN}")
    categories, entries, errors = catalog._load(catalog_dir)
    if errors:
        raise ResearchError("목록에 문제가 있다. catalog.py check로 먼저 고친다: " + "; ".join(errors[:5]))
    ids = catalog_plugin_ids(entries)
    result: dict = {
        "state_id": state_id(state_path),
        "baseline": state["recorded"],
        "baseline_refs": state["refs"],
        "refs": {},
        "official": {"total": 0, "new": []},
        "community": {"total": 0, "new": []},
        "changelog": None,
        "watched_changes": {"total": 0, "shown": []},
        "stale": {"total": 0, "shown": []},
        "room": room(entries, categories),
        "warnings": [],
    }
    watched: list[dict] = []
    for market in MARKETS:
        try:
            latest = resolve_ref(market, None, fetch)
            _, old, _ = parse_marketplace(read_source(market, state["refs"][market], fetch))
            name, new, renames = parse_marketplace(read_source(market, latest, fetch))
        except ResearchError as error:
            result["warnings"].append(f"{market}: {error}")
            continue
        name = name or MARKET_NAMES[market]
        names = new_names(old, new, renames, state["backlog"][market])
        shown, _ = split_shown(names)
        result[market] = {"total": len(names), "new": [_new_item(new[n], f"{n}@{name}" in ids) for n in shown]}
        watched += watched_changes(old, new, renames, ids, name)
        result["refs"][market] = latest
    try:
        latest = resolve_ref("changelog", None, fetch)
        versions = changelog_versions(read_source("changelog", latest, fetch))
        since = state["changelog_version"]
        if since not in versions:
            raise ResearchError(f"기준 판 {since}이 지금 바뀐 기록에 없다")
        result["changelog"] = {"since": since, "new_versions": versions.index(since)}
        result["refs"]["changelog"] = latest
    except ResearchError as error:
        result["warnings"].append(f"changelog: {error}")
    result["watched_changes"] = {"total": len(watched), "shown": watched[:WATCHED_SHOWN]}
    stale = stale_entries(entries, today)
    result["stale"] = {"total": len(stale), "shown": stale[:STALE_SHOWN]}
    _fit(result)
    return result


def plugin_details(plugins: dict[str, dict], names: list[str]) -> list[dict]:
    """고른 플러그인의 항목. 값은 DETAIL_CUT자까지, 글이 아닌 값은 JSON 글로."""
    if not 1 <= len(names) <= DETAIL_NAMES:
        raise ResearchError(f"--names는 1~{DETAIL_NAMES}개 준다 (지금 {len(names)}개)")
    found = []
    for name in names:
        plugin = plugins.get(name)
        if plugin is None:
            found.append({"name": _cut(name, 80), "found": False})
            continue
        fields: dict = {}
        for key, value in list(plugin.items())[:DETAIL_KEYS]:
            if key == "name":
                continue
            if key == "source":
                fields[key] = compact_source(value)
            elif value is None or isinstance(value, (bool, int, float)):
                fields[key] = value
            else:
                fields[_cut(key, 40)] = _cut(value, DETAIL_CUT)
        found.append({"name": name, "found": True, "fields": fields})
    return found


def _print(data) -> None:
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main(argv: list[str] | None = None, fetch=fetch_text, runner=subprocess.run) -> int:
    parser = argparse.ArgumentParser(description="자동 조사의 원본 받기와 기준 기록")
    commands = parser.add_subparsers(dest="command", required=True)

    scanner = commands.add_parser("scan", help="지난번 뒤로 새로 나오거나 바뀐 것 (읽기만 함)")
    scanner.add_argument("--state", type=Path, required=True, help="기준 파일")
    scanner.add_argument("--catalog", type=Path, default=CATALOG_DIR, help="목록 폴더")

    pager = commands.add_parser("changelog", help="바뀐 기록 한 쪽 (읽기만 함)")
    pager.add_argument("--state", type=Path, required=True, help="기준 파일")
    pager.add_argument("--ref", required=True, help="scan이 알려 준 바뀐 기록의 커밋")
    pager.add_argument("--after", help="앞 쪽의 next_after")

    detail = commands.add_parser("plugins", help="고른 플러그인의 자세한 항목 (읽기만 함)")
    detail.add_argument("--market", choices=MARKETS, required=True)
    detail.add_argument("--ref", required=True, help="그 목록의 커밋 (scan의 refs나 baseline_refs)")
    detail.add_argument("--names", default="", help=f"플러그인 이름 1~{DETAIL_NAMES}개 (쉼표로)")

    differ = commands.add_parser("changes", help="이 브랜치에서 바뀐 설명 파일 (읽기만 함)")
    differ.add_argument("--base", required=True, help="견줄 브랜치 (보통 main)")

    write = commands.add_parser("record", help="어디까지 봤는지 기준 파일에 적는다")
    write.add_argument("--state", type=Path, required=True, help="기준 파일")
    how = write.add_mutually_exclusive_group(required=True)
    how.add_argument("--as-of", help="처음 한 번: 이 날짜(YYYY-MM-DD)의 세 곳을 기준으로")
    how.add_argument("--refs", help="scan이 본 판: 곳=커밋[,곳=커밋…]")
    write.add_argument("--state-id", help="scan이 준 state_id (--refs와 같이)")
    write.add_argument("--changelog-through", help="바뀐 기록에서 마지막으로 읽은 판")

    args = parser.parse_args(argv)
    try:
        if args.command == "scan":
            _print(scan(args.state, args.catalog, fetch, date.today()))
            return 0
        if args.command == "changelog":
            state = load_state(args.state)
            if state is None:
                raise ResearchError(f"기준 파일이 없다: {args.state}. {FIRST_RUN}")
            text = read_source("changelog", args.ref, fetch)
            _print(changelog_page(text, state["changelog_version"], args.after))
            return 0
        if args.command == "plugins":
            names = [n.strip() for n in args.names.split(",") if n.strip()]
            if not 1 <= len(names) <= DETAIL_NAMES:
                raise ResearchError(f"--names는 1~{DETAIL_NAMES}개 준다 (지금 {len(names)}개)")
            _, plugins, _ = parse_marketplace(read_source(args.market, args.ref, fetch))
            _print({"market": args.market, "ref": args.ref, "plugins": plugin_details(plugins, names)})
            return 0
        if args.command == "changes":
            print(changes(args.base, runner))
            return 0
        if args.command == "record":
            if args.as_of is not None:
                if args.changelog_through:
                    raise ResearchError("--changelog-through는 --refs와 같이 준다")
                state = record_baseline(args.state, args.as_of, fetch)
            else:
                if not args.state_id:
                    raise ResearchError("--refs는 scan이 준 --state-id와 같이 준다")
                refs = _parse_refs(args.refs)
                state = record_refs(
                    args.state, refs, args.changelog_through, fetch, date.today().isoformat(), args.state_id
                )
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
