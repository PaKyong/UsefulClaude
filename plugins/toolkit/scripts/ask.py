#!/usr/bin/env python3
"""물어보기 명령(/toolkit:ask)이 부르는 스크립트. 판단이 필요 없는 일만 한다.

- find: 이름이나 링크로 목록과 초안에서 찾는다(읽기만 함)
- list: 하고 싶은 일 질문에 쓸 짧은 목록(읽기만 함)

결과는 JSON으로 찍는다. 파이썬 기본 기능만 쓴다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import catalog

HOME_MARKETPLACE = "usefulclaude"
CATALOG_DIR = Path(__file__).resolve().parent.parent / "catalog"
LIMIT = 10
MATCH_ORDER = ("link", "repo", "exact", "partial")
VERDICT_ORDER = tuple(catalog.VERDICTS)
# `주인/저장소` 꼴의 GitHub 줄임 주소. 앞은 GitHub 사용자 이름 꼴, 뒤는 저장소 이름 꼴.
REPO_SHORTHAND = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9][A-Za-z0-9._-]*$")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")


class AskError(Exception):
    """이어갈 수 없는 입력. 문구는 사람에게 그대로 보여 준다."""


def normalize_link(text: str) -> str:
    """링크를 비교하기 좋은 꼴로 바꾼다.

    앞의 http(s)://, 주소의 www., 뒤의 #…, /, .git을 뗀다. 물음표 뒤의 값은 utm_으로 시작하는 것만 뺀다.
    주소(호스트)는 소문자로. github.com은 경로도 소문자로(다른 곳은 대소문자가 뜻을 가질 수 있어 그대로 둔다).
    """
    text = SCHEME.sub("", text.strip()).split("#", 1)[0]
    path, _, query = text.partition("?")
    host, _, rest = path.partition("/")
    host = host.lower()
    if host.startswith("www."):
        host = host[4:]
    rest = rest.rstrip("/")
    if rest.endswith(".git"):
        rest = rest[:-4].rstrip("/")
    if host == "github.com":
        rest = rest.lower()
    kept = [part for part in query.split("&") if part and not part.lower().startswith("utm_")]
    link = f"{host}/{rest}" if rest else host
    return f"{link}?{'&'.join(kept)}" if kept else link


def link_query(query: str) -> str | None:
    """질의가 링크면 정리한 링크, 아니면 None.

    링크로 보는 것: ://가 있다 / 첫 / 앞 부분에 점이 있다(docs.anthropic.com/…) / 주인/저장소 꼴(GitHub로 본다).
    빈칸이 든 질의는 링크가 아니다.
    """
    query = query.strip()
    if not query or any(ch.isspace() for ch in query):
        return None
    if "://" in query:
        return normalize_link(query)
    if REPO_SHORTHAND.match(query):
        return normalize_link(f"github.com/{query}")
    head, slash, _ = query.partition("/")
    if slash and "." in head:
        return normalize_link(query)
    return None


def github_repo(link: str) -> str | None:
    """정리된 링크가 github.com/<주인>/<저장소>/…면 github.com/<주인>/<저장소>."""
    parts = link.split("?", 1)[0].split("/")
    if len(parts) >= 3 and parts[0] == "github.com" and parts[1] and parts[2]:
        return "/".join(parts[:3])
    return None


def is_home_repo(project: Path) -> bool:
    """이 저장소(마켓플레이스 usefulclaude)인지 본다.

    상관없는 프로젝트를 이 저장소로 보지 않는 것까지만 지킨다. 이 저장소를 베낀 폴더도 참이 된다.
    """
    project = Path(project)
    try:
        data = json.loads((project / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return (
        isinstance(data, dict)
        and data.get("name") == HOME_MARKETPLACE
        and (project / "plugins" / "toolkit" / "catalog" / "categories.json").is_file()
    )


def catalog_dir_for(project: Path | None) -> Path:
    """이 저장소면 그 폴더의 목록(아직 커밋하지 않은 설명 파일까지 보이게), 아니면 플러그인 안의 목록."""
    if project is not None and is_home_repo(project):
        return Path(project) / "plugins" / "toolkit" / "catalog"
    return CATALOG_DIR


def compact(entry: dict) -> dict:
    """find 결과 항목."""
    keys = ("id", "name", "kind", "categories", "verdict", "evidence", "summary", "checked")
    item = {key: entry.get(key) for key in keys}
    item["path"] = str(entry.get("_path", ""))
    return item


def brief(entry: dict) -> dict:
    """list 결과 항목."""
    return {key: entry.get(key) for key in ("id", "name", "kind", "categories", "verdict", "summary")}


def _text(value) -> str:
    """글자가 아닌 값(덜 고친 초안의 목록 꼴 이름 등)은 빈 글자로 본다."""
    return value if isinstance(value, str) else ""


def _inside(short: str, long: str, site_ok: bool = False) -> bool:
    """long이 short 아래(/ 경계)에 있는지. GitHub 저장소 맨 위까지인 short는 너무 넓어서 뺀다.

    사이트 주소만인 short(경로 없음)는 site_ok일 때만 받는다. 설명 파일의 출처가 사이트 주소면 그 사이트가
    그 도구이지만, 질의가 사이트 주소(code.claude.com 같은)면 그 아래 출처가 모두 걸리기 때문이다.
    """
    if not long.startswith(short + "/"):
        return False
    if short.split("/", 1)[0] == "github.com":
        return len(short.split("/")) > 3
    return site_ok or "/" in short


def _install_mentions(install: str, owner_repo: str) -> bool:
    """install 글에 주인/저장소가 낱말로 들어 있는지(뒤의 .git은 받는다)."""
    pattern = rf"(?<![a-z0-9._-]){re.escape(owner_repo)}(?:\.git)?(?![a-z0-9_-]|\.[a-z0-9])"
    return re.search(pattern, install.lower()) is not None


def _link_match(entry: dict, query: str) -> str | None:
    query_repo = github_repo(query)
    found = None
    sources = entry.get("sources")
    for source in sources if isinstance(sources, list) else []:
        if not isinstance(source, str):
            continue
        link = normalize_link(source)
        if link == query or _inside(link, query, site_ok=True) or _inside(query, link):
            return "link"
        if query_repo and github_repo(link) == query_repo:
            found = "repo"
    install = _text(entry.get("install"))
    if query_repo and install and _install_mentions(install, query_repo.split("/", 1)[1]):
        return "link" if query == query_repo else "repo"
    return found


def _is_word_char(ch: str) -> bool:
    return ch == "-" or ch.isdigit() or "a" <= ch <= "z"


def _has_word(text: str, word: str) -> bool:
    """word가 text 안에 낱말로 있는지. 앞뒤가 영어 소문자·숫자·-가 아니면 경계로 본다(한국어 조사도 경계)."""
    start = text.find(word)
    while start != -1:
        end = start + len(word)
        before = text[start - 1] if start else ""
        after = text[end] if end < len(text) else ""
        if not (before and _is_word_char(before)) and not (after and _is_word_char(after)):
            return True
        start = text.find(word, start + 1)
    return False


def _name_match(entry: dict, query: str) -> str | None:
    query = query.strip().lower()
    if not query:
        return None
    entry_id = _text(entry.get("id")).lower()
    name = _text(entry.get("name")).lower()
    core = name.split(" (", 1)[0].strip()
    if entry_id and entry_id in (query, re.sub(r"\s+", "-", query)):
        return "exact"
    if core and core == query:
        return "exact"
    if query in entry_id or query in name:
        return "partial"
    for word in (entry_id, core):
        if len(word) >= 4 and _has_word(query, word):
            return "partial"
    return None


def _rank(items: list[dict], query: str, link: str | None) -> list[dict]:
    found = []
    for item in items:
        match = _link_match(item, link) if link else _name_match(item, query)
        if match:
            key = (MATCH_ORDER.index(match), _text(item.get("name")).lower(), _text(item.get("id")))
            found.append((key, item, match))
    found.sort(key=lambda row: row[0])
    return [dict(compact(item), match=match) for _, item, match in found[:LIMIT]]


def find(entries: list[dict], drafts: list[dict], query: str) -> dict:
    """이름이나 링크로 찾는다. 비추천도 찾는다("왜 권하지 않는지"가 답이 되므로).

    링크 질의: 출처가 같거나 한쪽이 다른 쪽 아래면 link, GitHub 저장소만 같으면 repo.
    이름 질의: id나 이름 앞부분(괄호 앞)이 같으면 exact, 한쪽이 다른 쪽에 들어 있으면 partial.
    """
    link = link_query(query)
    return {"query": query, "entries": _rank(entries, query, link), "drafts": _rank(drafts, query, link)}


def list_entries(entries: list[dict], categories: list[dict], wanted: list[str] | None) -> list[dict]:
    """비추천을 뺀 짧은 목록. wanted가 있으면 그 분야에 든 것만. 추천이 먼저 온다."""
    ids = [c["id"] for c in categories]
    if wanted:
        unknown = [w for w in wanted if w not in ids]
        if unknown:
            raise AskError(f"모르는 분야: {', '.join(unknown)} (쓸 수 있는 분야: {', '.join(ids)})")
    rows = [
        e for e in entries
        if e.get("verdict") != "rejected" and (not wanted or any(c in wanted for c in e["categories"]))
    ]
    rows.sort(key=lambda e: (VERDICT_ORDER.index(e["verdict"]), e["name"].lower(), e["id"]))
    return [brief(e) for e in rows]


def _read_drafts(drafts_dir: Path | None) -> list[dict]:
    if drafts_dir is None or not Path(drafts_dir).is_dir():
        return []
    drafts = []
    for path in sorted(Path(drafts_dir).glob("*.md")):
        try:
            drafts.append(catalog.parse_entry(path))
        except (catalog.EntryError, OSError, UnicodeDecodeError):
            continue
    return drafts


def _ids(text: str) -> list[str]:
    return [part.strip() for part in (text or "").split(",") if part.strip()]


def _print(data) -> None:
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="물어보기 명령의 목록 찾기")
    commands = parser.add_subparsers(dest="command", required=True)

    finder = commands.add_parser("find", help="이름이나 링크로 찾기 (읽기만 함)")
    finder.add_argument("--query", required=True, help="이름이나 링크. -로 시작하면 --query=값 꼴로 준다")
    finder.add_argument("--project", type=Path, help="지금 프로젝트 폴더")
    finder.add_argument("--drafts", type=Path, help="초안 폴더")

    lister = commands.add_parser("list", help="하고 싶은 일 질문에 쓸 짧은 목록 (읽기만 함)")
    lister.add_argument("--project", type=Path, help="지금 프로젝트 폴더")
    lister.add_argument("--categories", default="", help="분야 id (쉼표로). 안 주면 전부")

    args = parser.parse_args(argv)
    home = args.project is not None and is_home_repo(args.project)
    catalog_dir = catalog_dir_for(args.project)
    categories, entries, errors = catalog._load(catalog_dir)
    if errors:
        for line in errors:
            print(line)
        print(f"목록에 문제 {len(errors)}개. 멈췄다")
        return 1

    try:
        if args.command == "find":
            result = find(entries, _read_drafts(args.drafts), args.query)
            result["home_repo"] = home
            _print(result)
            return 0
        _print({
            "home_repo": home,
            "entries_dir": str(catalog_dir / "entries"),
            "entries": list_entries(entries, categories, _ids(args.categories)),
        })
        return 0
    except AskError as error:
        print(error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
