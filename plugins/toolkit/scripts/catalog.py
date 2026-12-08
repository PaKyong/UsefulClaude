#!/usr/bin/env python3
"""목록(catalog)의 설명 파일을 읽고, 검사하고, 분야별 표를 만든다.

파이썬 기본 기능만 쓴다. 설명 파일의 형식은 catalog/WRITING.md에 있다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import scan

KINDS = {
    "plugin": "플러그인",
    "skill": "스킬",
    "mcp": "MCP 도구",
    "hook": "훅",
    "template": "설정 틀",
    "tool": "기타 도구",
    "method": "방법",
}
VERDICTS = {"recommended": "추천", "try": "써 볼 만함", "watch": "지켜보기", "rejected": "비추천"}
# 판단의 높낮이. 세팅 명령의 "올라감"이 이것으로 견준다
VERDICT_RANK = {"rejected": 0, "watch": 1, "try": 2, "recommended": 3}
EVIDENCE = {"official": "공식", "multiple": "여러 곳", "single": "한 곳"}
SCOPES = ("user", "project")
REQUIRED = (
    "id", "name", "kind", "categories", "verdict", "evidence",
    "summary", "sources", "checked",
)
TOOL_REQUIRED = ("install", "grants", "scope")
LIST_KEYS = ("categories", "sources", "signals")
MAX_PER_CATEGORY = 12
MAX_RECOMMENDED = 3
# 세팅 명령과 물어보기의 목록 출력이 분야가 다 차도 한도(3만 자) 안에 들게 하는 길이.
# start(시작하는 법)는 세팅이 끝날 때 쓰는 안내 문서에만 나온다
MAX_LENGTH = {"name": 60, "summary": 160, "start": 200}
# 시작하는 법을 꼭 적는 판단. 안내 문서에 넣는 것이 이 둘이다
START_REQUIRED = ("recommended", "try")
BODY_HEADINGS = ("## 무엇인가", "## 왜 이렇게 판단했나")
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# install은 사람이 터미널에 그대로 붙여 넣는 칸이다. 웹에서 옮긴 글에 섞인 셸 기호가 다른 명령을 돌리지 않게 막는다.
INSTALL_FORBIDDEN = ";|&$`<>"


class EntryError(Exception):
    """설명 파일을 읽을 수 없을 때."""


def _unquote(text: str) -> str:
    text = text.strip()
    if len(text) >= 2 and text[0] == text[-1] == '"':
        return text[1:-1]
    return text


def parse_entry(path: Path) -> dict:
    """설명 파일 하나를 읽어 맨 위 항목들과 본문(_body), 경로(_path)를 돌려준다."""
    path = Path(path)
    return parse_entry_text(path.read_text(encoding="utf-8"), path)


def parse_entry_text(text: str, path: Path) -> dict:
    """설명 파일 내용(글)을 읽는다. path는 오류 문구와 _path에만 쓴다."""
    path = Path(path)
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise EntryError(f"{path.name}: 맨 위에 항목 구역(---)이 없다")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise EntryError(f"{path.name}: 항목 구역이 ---로 닫히지 않았다") from None

    entry: dict = {}
    list_key = None
    for number, raw in enumerate(lines[1:end], start=2):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and list_key is not None:
            entry[list_key].append(_unquote(stripped[2:]))
            continue
        key, sep, value = stripped.partition(":")
        if not sep or (value and not value.startswith(" ")):
            raise EntryError(f"{path.name}: {number}번째 줄을 읽을 수 없다: {stripped}")
        key, value = key.strip(), value.strip()
        if not value:
            entry[key] = []
            list_key = key
        elif value.startswith("[") and value.endswith("]"):
            entry[key] = [_unquote(v) for v in value[1:-1].split(",") if v.strip()]
            list_key = None
        else:
            entry[key] = _unquote(value)
            list_key = None

    entry["_body"] = "\n".join(lines[end + 1:])
    entry["_path"] = path
    return entry


def load_categories(path: Path) -> list[dict]:
    """분야 목록을 읽는다. 원소는 {"id", "name", "group"}."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_categories(categories: list[dict]) -> list[str]:
    """categories.json의 단서(signals)를 검사한다. 단서는 프로젝트 종류 분야에만 적는다."""
    errors: list[str] = []
    for category in categories:
        if "signals" not in category:
            continue
        cid, signals = category.get("id"), category["signals"]
        if category.get("group") != "project":
            errors.append(f"분야 '{cid}'는 공통 분야라 단서(signals)를 적지 않는다")
        elif not isinstance(signals, list):
            errors.append(f"분야 '{cid}': signals는 목록으로 적는다")
        else:
            errors.extend(f"분야 '{cid}': {problem}" for problem in scan.signal_problems(signals))
    return errors


def _choices(values) -> str:
    return ", ".join(sorted(values))


def validate_entry(entry: dict, category_ids: set[str]) -> list[str]:
    """설명 파일 하나의 문제를 한국어 문구로 돌려준다. 문제가 없으면 빈 목록."""
    errors: list[str] = []

    # [가, 나] 꼴은 categories, sources, signals에만 쓴다. 다른 항목이 목록이면 아래 검사가 깨지므로 여기서 멈춘다.
    listed = [
        key for key, value in entry.items()
        if not key.startswith("_") and key not in LIST_KEYS and isinstance(value, list) and value
    ]
    if listed:
        return [f"{key} 항목은 값 하나만 적는다 ([가, 나] 꼴은 categories, sources, signals에만 쓴다)" for key in listed]

    for key in REQUIRED:
        if not entry.get(key):
            errors.append(f"{key} 항목이 없다")

    entry_id = entry.get("id")
    if entry_id:
        stem = entry["_path"].stem
        if not ID_PATTERN.match(entry_id):
            errors.append(f"id는 영어 소문자, 숫자, 하이픈만 쓴다: {entry_id}")
        elif entry_id != stem:
            errors.append(f"id({entry_id})가 파일 이름({stem})과 다르다")

    for key, allowed in (("kind", KINDS), ("verdict", VERDICTS), ("evidence", EVIDENCE)):
        value = entry.get(key)
        if value and value not in allowed:
            errors.append(f"{key}에 쓸 수 없는 값: {value} (쓸 수 있는 값: {_choices(allowed)})")

    categories = entry.get("categories")
    if categories:
        if not isinstance(categories, list):
            errors.append("categories는 [가, 나] 꼴의 목록으로 적는다")
        else:
            unknown = [c for c in categories if c not in category_ids]
            if unknown:
                errors.append(
                    f"모르는 분야: {', '.join(unknown)} (쓸 수 있는 분야: {_choices(category_ids)})"
                )

    signals = entry.get("signals")
    if signals:
        if not isinstance(signals, list):
            errors.append('signals는 목록으로 적는다 (["package:이름", "file:패턴"] 꼴)')
        else:
            errors.extend(scan.signal_problems(signals))

    if entry.get("verdict") in START_REQUIRED and not entry.get("start"):
        errors.append("start 항목이 없다 (추천과 써 볼 만함은 시작하는 법을 꼭 적는다)")

    if entry.get("verdict") == "recommended" and entry.get("evidence") == "single":
        errors.append("한 곳에서만 본 것은 추천으로 올릴 수 없다 (verdict를 try나 watch로 하거나 출처를 더 찾는다)")

    sources = entry.get("sources")
    if sources:
        if not isinstance(sources, list):
            errors.append("sources는 목록으로 적는다")
        else:
            for source in sources:
                if not source.startswith(("http://", "https://")):
                    errors.append(f"출처는 링크여야 한다: {source}")

    checked = entry.get("checked")
    if checked:
        try:
            if not DATE_PATTERN.match(checked):
                raise ValueError
            date.fromisoformat(checked)
        except (ValueError, TypeError):
            errors.append(f"checked는 YYYY-MM-DD 꼴의 실제 날짜여야 한다: {checked}")

    if entry.get("kind") != "method":
        for key in TOOL_REQUIRED:
            if not entry.get(key):
                errors.append(f"{key} 항목이 없다 (방법이 아닌 것은 꼭 적는다)")
        scope = entry.get("scope")
        if scope and scope not in SCOPES:
            errors.append(f"scope에 쓸 수 없는 값: {scope} (쓸 수 있는 값: {', '.join(SCOPES)})")

    for key, limit in MAX_LENGTH.items():
        value = entry.get(key)
        if isinstance(value, str) and len(value) > limit:
            errors.append(f"{key}은 {limit}자까지 쓴다 (지금 {len(value)}자)")

    install = entry.get("install")
    if isinstance(install, str):
        found = "".join(ch for ch in INSTALL_FORBIDDEN if ch in install)
        if found:
            errors.append(
                f"install에 셸 기호를 쓰지 않는다: {' '.join(found)} (사람이 터미널에 그대로 붙여 넣는 칸이다. "
                "바꿔 넣을 자리는 YOUR_BOT_TOKEN처럼 대문자 낱말로 적는다)"
            )

    body = entry.get("_body", "")
    for heading in BODY_HEADINGS:
        if heading not in body:
            errors.append(f"본문에 '{heading}' 칸이 없다")

    return errors


def load_entries(entries_dir: Path, category_ids: set[str]) -> tuple[list[dict], list[str]]:
    """폴더의 설명 파일을 모두 읽는다. (읽힌 설명 파일들, '파일이름: 문구' 꼴의 오류들)"""
    entries: list[dict] = []
    errors: list[str] = []
    for path in sorted(Path(entries_dir).glob("*.md")):
        try:
            entry = parse_entry(path)
        except EntryError as error:
            errors.append(str(error))
            continue
        entries.append(entry)
        errors.extend(f"{path.name}: {message}" for message in validate_entry(entry, category_ids))
    return entries, errors


def check_caps(entries: list[dict], categories: list[dict]) -> list[str]:
    """분야마다 설명 파일 수와 추천 수가 한도를 넘지 않는지 본다. 여러 분야에 걸친 것은 분야마다 센다."""
    errors: list[str] = []
    for category in categories:
        rows = [e for e in entries if isinstance(e.get("categories"), list) and category["id"] in e["categories"]]
        recommended = sum(1 for e in rows if e.get("verdict") == "recommended")
        if len(rows) > MAX_PER_CATEGORY:
            errors.append(f"분야 '{category['name']}'에 설명 파일 {len(rows)}개 ({MAX_PER_CATEGORY}개까지)")
        if recommended > MAX_RECOMMENDED:
            errors.append(f"분야 '{category['name']}'에 추천 {recommended}개 ({MAX_RECOMMENDED}개까지)")
    return errors


def _load(catalog_dir: Path) -> tuple[list[dict], list[dict], list[str]]:
    categories = load_categories(catalog_dir / "categories.json")
    entries, errors = load_entries(catalog_dir / "entries", {c["id"] for c in categories})
    errors.extend(validate_categories(categories))
    errors.extend(check_caps(entries, categories))
    return categories, entries, errors


def _check(catalog_dir: Path) -> int:
    _, entries, errors = _load(catalog_dir)
    if errors:
        for line in errors:
            print(line)
        print(f"문제 {len(errors)}개")
        return 1
    print(f"설명 파일 {len(entries)}개, 문제 없음")
    return 0


GROUPS = (("project", "프로젝트 종류"), ("common", "공통 작업"))
INDEX_HEADER = (
    "# 분야별 정리\n\n"
    "이 파일은 스크립트가 만든다. 직접 고치지 않는다. "
    "고치려면 entries/ 의 설명 파일을 고치고 `catalog.py index`를 실행한다.\n"
)
TABLE_HEADER = "| 판단 | 이름 | 종류 | 한 줄 설명 | 근거 |\n|---|---|---|---|---|"


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_index(entries: list[dict], categories: list[dict]) -> str:
    """분야별 표(README.md의 내용)를 만든다."""
    verdict_order = list(VERDICTS)
    parts = [INDEX_HEADER]
    for group, title in GROUPS:
        parts.append(f"## {title}\n")
        for category in (c for c in categories if c["group"] == group):
            parts.append(f"### {category['name']}\n")
            rows = sorted(
                (e for e in entries if category["id"] in e["categories"]),
                key=lambda e: (verdict_order.index(e["verdict"]), e["name"].lower(), e["id"]),
            )
            if not rows:
                parts.append("아직 없음\n")
                continue
            lines = [TABLE_HEADER]
            for e in rows:
                lines.append(
                    f"| {VERDICTS[e['verdict']]} | [{_cell(e['name'])}](entries/{e['id']}.md) "
                    f"| {KINDS[e['kind']]} | {_cell(e['summary'])} "
                    f"| {EVIDENCE[e['evidence']]} |"
                )
            parts.append("\n".join(lines) + "\n")
    return "\n".join(parts)


def _index(catalog_dir: Path, check_only: bool) -> int:
    categories, entries, errors = _load(catalog_dir)
    if errors:
        for line in errors:
            print(line)
        print(f"문제 {len(errors)}개. 표를 만들지 않았다")
        return 1
    text = render_index(entries, categories)
    readme = catalog_dir / "README.md"
    if check_only:
        if readme.exists() and readme.read_text(encoding="utf-8") == text:
            print("표가 설명 파일과 같다")
            return 0
        print("표가 설명 파일과 다르다. index를 다시 실행하라")
        return 1
    readme.write_text(text, encoding="utf-8")
    print(f"분야별 표를 만들었다: {readme}")
    return 0


def main(argv: list[str] | None = None) -> int:
    default_catalog = Path(__file__).resolve().parent.parent / "catalog"
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--catalog", type=Path, default=default_catalog, help="목록 폴더")
    parser = argparse.ArgumentParser(description="목록의 설명 파일을 검사하고 분야별 표를 만든다")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", parents=[common], help="설명 파일에 빠지거나 틀린 것이 없는지 검사")
    index = commands.add_parser("index", parents=[common], help="분야별 표(README.md) 만들기")
    index.add_argument("--check", action="store_true", help="표를 쓰지 않고, 지금 표가 맞는지만 본다")
    args = parser.parse_args(argv)

    if args.command == "check":
        return _check(args.catalog)
    return _index(args.catalog, args.check)


if __name__ == "__main__":
    sys.exit(main())
