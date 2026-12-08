#!/usr/bin/env python3
"""세팅 명령(/toolkit:setup)이 부르는 스크립트. 판단이 필요 없는 일만 한다.

- scan:      프로젝트를 훑어 분야 근거, 이 프로젝트가 쓰는 것, 요약을 JSON으로 찍는다(읽기만 함)
- recommend: 고른 분야와 공통 분야의 목록 글과 번호표를 JSON으로 찍는다(읽기만 함). 목록 글은 render가 그린다.
             스스로 훑어보고, 단서가 맞은 항목은 맨 위 "이 프로젝트가 쓰는 것"에 모은다
- details:   고른 항목의 까는 법을 JSON으로 찍는다(읽기만 함)
- record:    고른 것과 고르지 않은 것을 <프로젝트>/.claude/toolkit-setup.json에 적는다

파이썬 기본 기능만 쓴다.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

import catalog
import scan

STATE_FILE = Path(".claude/toolkit-setup.json")
CATALOG_DIR = Path(__file__).resolve().parent.parent / "catalog"
# 플러그인 id는 `<이름>@<곳>`. 이름과 곳은 영문·숫자로 시작하고 끝나며, 가운데에만 점·밑줄·붙임표를 받는다.
# 이 스크립트가 만드는 설치 명령(install_command)에 셸 기호(; | $ ` 등)나 옵션처럼 보이는 글(-로 시작)이
# 실리지 않게 하려는 것이다. 설치 명령을 만들 수 없어 install 글을 그대로 보여 주는 길은
# catalog.py check가 install의 셸 기호를 막는다.
NAME = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
PLUGIN_ID = re.compile(rf"{NAME}@{NAME}")
INSTALL_PATTERN = re.compile(r"(?:claude plugin install|/plugin install)\s+(\S+)")
# 명령 한 줄뿐인 install 글(끝에 마침표나 쉼표 하나는 받는다). 앞의 "클로드 안에서 "는 어디서 치는지만
# 알려 주므로 받아 준다. 글 전체가 맞아야 하므로(fullmatch) 뒤에 다른 줄이나 글이 붙으면 맞지 않는다.
SINGLE_COMMAND = re.compile(
    rf"(?:클로드 안에서 )?(?:claude plugin install|/plugin install) (?P<id>{NAME}@{NAME})[.,]?"
)
CHECK_FAILED = "설치 여부를 확인하지 못했다. '설치됨' 표시가 없다"
# 목록 글이 이 길이를 넘으면 차례로 줄인다(SHRINK_STEPS). 분야가 다 찬 목록으로 모든 분야를 고르고
# 모든 항목에 단서가 맞아도 출력(목록 글 + 번호표)이 한도(3만 자) 안에 들게 하는 길이다
TEXT_LIMIT = 18000
# 줄이는 차례: 1 분야 칸의 써 볼 만함을 이름만, 2 "이 프로젝트가 쓰는 것"의 지켜보기를 이름만,
# 3 "이 프로젝트가 쓰는 것"의 써 볼 만함을 이름만. 추천은 늘 한 줄 설명까지 둔다
SHRINK_STEPS = 3
# 근거(쓰는 것)는 항목마다 두 개, 하나에 40자까지
CLUE_COUNT = 2
CLUE_LIMIT = 40
# scan 출력에 싣는 "이 프로젝트가 쓰는 것"의 수. 넘는 것은 match_count로만 알린다
MATCH_LIMIT = 30
MATCHED_TITLE = "### 이 프로젝트가 쓰는 것"
TOOLS_TITLE = "### 깔 것 (플러그인·스킬·MCP 도구)"
METHODS_TITLE = "### 방법 (깔 것 없이 따라 하기)"
NOTES = {
    "upgraded": " (새로 올라감)",
    "pending": " (지난번에 골랐는데 아직 안 깔림)",
    "accepted": " (지난번에 고름)",
    "declined": " (지난번에 거절함)",
}


class SetupError(Exception):
    """세팅을 이어갈 수 없는 입력. 문구는 사람에게 그대로 보여 준다."""


def empty_state() -> dict:
    # matched_shown: "이 프로젝트가 쓰는 것" 칸에서 보여 준 적 있는 id. 분야 칸에서 거절한 것을 이 칸에서 한 번 더 묻는 데 쓴다
    return {"categories": [], "decisions": {}, "seen": {}, "matched_shown": []}


def plugin_id(install: str) -> str | None:
    """install 글에서 처음 나오는 `<이름>@<곳>`. 없으면 None."""
    match = INSTALL_PATTERN.search(install or "")
    if not match:
        return None
    token = match.group(1).rstrip(",.")
    return token if PLUGIN_ID.fullmatch(token) else None


def install_command(entry: dict) -> str | None:
    """install 글이 플러그인 설치 명령 한 줄뿐일 때만 터미널 명령을 만든다. 아니면 None."""
    match = SINGLE_COMMAND.fullmatch((entry.get("install") or "").strip())
    if not match:
        return None
    command = f"claude plugin install {match.group('id')}"
    if entry.get("scope") == "project":
        command += " --scope project"
    return command


def installed_plugins(project: Path, runner=subprocess.run) -> set[str] | None:
    """이 프로젝트에서 쓰이는 플러그인 id. 확인하지 못하면 None."""
    try:
        done = runner(
            ["claude", "plugin", "list", "--json"],
            cwd=str(project),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if done.returncode != 0:
        return None
    try:
        listing = json.loads(done.stdout)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(listing, list):
        return None
    here = Path(project).resolve()
    found: set[str] = set()
    for item in listing:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            continue
        scope = item.get("scope")
        if scope == "user":
            found.add(item["id"])
        elif scope in ("project", "local") and item.get("projectPath"):
            if Path(item["projectPath"]).resolve() == here:
                found.add(item["id"])
    return found


def _by_id(entries: list[dict]) -> dict[str, dict]:
    return {e["id"]: e for e in entries}


def details(entries: list[dict], ids: list[str]) -> list[dict]:
    """고른 항목을 처리하는 데 필요한 것만."""
    known = _by_id(entries)
    unknown = [i for i in ids if i not in known]
    if unknown:
        raise SetupError(f"목록에 없는 id: {', '.join(unknown)}")
    rows = []
    for i in ids:
        e = known[i]
        rows.append(
            {
                "id": e["id"],
                "name": e.get("name"),
                "kind": e.get("kind"),
                "scope": e.get("scope"),
                "install": e.get("install"),
                "install_command": install_command(e),
                "plugin_id": plugin_id(e.get("install", "")),
                "path": str(e["_path"]) if e.get("_path") else None,
            }
        )
    return rows


def _valid_state(data) -> bool:
    return (
        isinstance(data, dict)
        and isinstance(data.get("categories", []), list)
        and isinstance(data.get("decisions", {}), dict)
        and isinstance(data.get("seen", {}), dict)
        and isinstance(data.get("matched_shown", []), list)
    )


def load_state(project: Path) -> tuple[dict, str | None]:
    """(지난 선택, 경고). 파일이 없으면 빈 상태, 깨졌으면 빈 상태와 경고."""
    path = Path(project) / STATE_FILE
    if not path.exists():
        return empty_state(), None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        data = None
    if not _valid_state(data):
        return empty_state(), (
            f"지난 선택 파일({path})을 읽지 못해 처음 실행처럼 보여 준다. "
            "이 파일이 그대로면 이번 선택을 기록하지 못한다. 지우거나 옮긴 뒤 다시 실행한다"
        )
    state = empty_state()
    state.update({k: data[k] for k in ("categories", "decisions", "seen", "matched_shown") if k in data})
    return state, None


def _ordered_categories(categories: list[dict], chosen: list[str]) -> list[dict]:
    """고른 프로젝트 종류(categories.json 순서) 다음 공통 분야 전부."""
    project_ids = [c["id"] for c in categories if c["group"] == "project"]
    wrong = [c for c in chosen if c not in project_ids]
    if wrong:
        raise SetupError(f"고를 수 없는 분야: {', '.join(wrong)}. 고를 수 있는 것: {', '.join(project_ids)}")
    picked = [c for c in categories if c["group"] == "project" and c["id"] in chosen]
    return picked + [c for c in categories if c["group"] == "common"]


def _placed(entries: list[dict], order: list[dict]) -> dict[str, list[dict]]:
    """분야 id → 그 분야에 놓을 설명 파일(비추천 빼고, 처음 걸리는 분야 하나에만)."""
    placed: dict[str, list[dict]] = {c["id"]: [] for c in order}
    for e in entries:
        if e.get("verdict") == "rejected":
            continue
        tags = e.get("categories") or []
        for c in order:
            if c["id"] in tags:
                placed[c["id"]].append(e)
                break
    return placed


def _clues(hits: list[str]) -> list[str]:
    """화면과 scan 출력에 옮길 근거. 백틱은 지운다(화면에서 백틱으로 감싸므로). 길면 뒤쪽(파일 이름)을 남긴다."""
    clues = []
    for hit in hits:
        text = scan.clean(str(hit).replace("`", ""), CLUE_LIMIT, tail=True)
        if text:
            clues.append(text)
        if len(clues) == CLUE_COUNT:
            break
    return clues


def matched_entries(entries: list[dict], found: dict) -> dict[str, list[str]]:
    """단서가 맞은 항목 id → 근거(비추천 빼고)."""
    matched = {}
    for e in entries:
        if e.get("verdict") == "rejected":
            continue
        hits = scan.match(e.get("signals") or [], found)
        if hits:
            matched[e["id"]] = hits
    return matched


def category_clues(categories: list[dict], found: dict) -> list[dict]:
    """단서가 맞은 프로젝트 종류 분야와 근거(categories.json 순서)."""
    rows = []
    for c in categories:
        if c.get("group") != "project":
            continue
        hits = scan.match(c.get("signals") or [], found)
        if hits:
            rows.append({"id": c["id"], "name": c["name"], "clues": _clues(hits)})
    return rows


def _status(e: dict, state: dict, installed: bool | None, show_all: bool, matched: bool = False) -> tuple[str, bool]:
    """(상태, 물을지). matched는 "이 프로젝트가 쓰는 것" 칸의 항목이다.

    그 칸에서는 봤던 것도 묻고, 분야 칸에서 거절한 것도 그 칸에서 아직 보여 준 적 없으면 한 번 더 묻는다.
    """
    decision = state["decisions"].get(e["id"])
    before = state["seen"].get(e["id"])
    if installed:
        return "installed", False
    if decision == "accepted" and installed is False:
        return "pending", True
    if decision == "accepted":
        return "accepted", show_all
    rank = catalog.VERDICT_RANK
    if isinstance(before, str) and before in rank and rank[before] < rank.get(e.get("verdict"), -1):
        return "upgraded", True
    if decision == "declined":
        return "declined", show_all or (matched and e["id"] not in state.get("matched_shown", []))
    if before is None:
        return "new", True
    return "seen", show_all or matched


def _item(e: dict, state: dict, installed_set: set[str] | None, show_all: bool, matched: bool = False) -> dict:
    pid = plugin_id(e.get("install", ""))
    installed = None if pid is None or installed_set is None else pid in installed_set
    status, ask = _status(e, state, installed, show_all, matched)
    return {
        "id": e["id"],
        "name": e.get("name"),
        "kind": e.get("kind"),
        "verdict": e.get("verdict"),
        "summary": e.get("summary"),
        "installed": installed,
        "status": status,
        "ask": ask,
    }


def build_recommendations(
    entries: list[dict],
    categories: list[dict],
    chosen: list[str],
    state: dict,
    installed: set[str] | None,
    show_all: bool,
    matched: dict[str, list[str]] | None = None,
) -> dict:
    """분야마다 추천, 써 볼 만함, 지켜보기. 사람에게 보일 글은 render가 만든다.

    matched(단서가 맞은 id → 근거)의 항목은 분야 칸에서 빼고 "matched"에 모은다. 고른 분야 밖의 것도 들어간다.
    """
    order = _ordered_categories(categories, chosen)
    known = _by_id(entries)
    rank = catalog.VERDICT_RANK
    hit = [known[i] for i in (matched or {}) if i in known and known[i].get("verdict") != "rejected"]
    hit.sort(key=lambda e: (-rank.get(e.get("verdict"), -1), str(e.get("name", "")).lower()))
    hit_items = [
        {**_item(e, state, installed, show_all, matched=True), "clues": _clues(matched[e["id"]])} for e in hit
    ]
    hit_ids = {e["id"] for e in hit}
    placed = _placed([e for e in entries if e["id"] not in hit_ids], order)
    shown = []
    for c in order:
        rows = sorted(placed[c["id"]], key=lambda e: str(e.get("name", "")).lower())
        grades = {
            grade: [_item(e, state, installed, show_all) for e in rows if e.get("verdict") == grade]
            for grade in ("recommended", "try", "watch")
        }
        shown.append({"id": c["id"], "name": c["name"], "group": c["group"], **grades})
    return {
        "previous_categories": list(state.get("categories", [])),
        "chosen": [c["id"] for c in order if c["group"] == "project"],
        "warnings": [],
        "matched": hit_items,
        "categories": shown,
    }


def _full_line(n: int, item: dict) -> str:
    label = catalog.VERDICTS[item["verdict"]]
    clues = item.get("clues")
    used = f" (쓰는 것: {', '.join(f'`{c}`' for c in clues)})" if clues else ""
    return f"- **{n}** {label} · {item['name']} — {item['summary']}{used}{NOTES.get(item['status'], '')}"


def _names_line(label: str, numbered: list[tuple[int, dict]]) -> str:
    names = " · ".join(f"**{n}** {item['name']}{NOTES.get(item['status'], '')}" for n, item in numbered)
    return f"- {label}: {names}"


def _draw(result: dict, level: int) -> dict:
    """level은 줄인 단계(0~SHRINK_STEPS). 번호는 글에 나오는 차례대로 붙는다."""
    lines: list[str] = []
    numbers: list[str] = []
    declinable: list[str] = []
    installed: list[str] = []

    def number(item: dict, matched: bool) -> int:
        numbers.append(item["id"])
        # "이 프로젝트가 쓰는 것"은 등급과 상관없이, 분야 칸은 추천·써 볼 만함과 안 깔린 것만 안 고르면 거절로 적는다
        wanted = matched or item["verdict"] in ("recommended", "try") or item["status"] == "pending"
        if wanted and item["status"] != "accepted":
            declinable.append(item["id"])
        return len(numbers)

    def grade_lines(pick: dict, names_for: set[str], matched: bool) -> list[str]:
        block: list[str] = []
        for grade in ("recommended", "try", "watch"):
            asked = [i for i in pick[grade] if i["ask"]]
            if not asked:
                continue
            if grade in names_for:
                block.append(_names_line(catalog.VERDICTS[grade], [(number(i, matched), i) for i in asked]))
            else:
                block += [_full_line(number(i, matched), i) for i in asked]
        return block

    hits = result.get("matched", [])
    if hits:
        pick = {grade: [i for i in hits if i["verdict"] == grade] for grade in ("recommended", "try", "watch")}
        names_for = {"watch"} if level >= 2 else set()
        if level >= 3:
            names_for.add("try")
        block = grade_lines(pick, names_for, matched=True)
        done = [i for i in hits if i["status"] == "installed"]
        if done:
            installed += [i["id"] for i in done]
            block.append("- 설치됨: " + ", ".join(str(i["name"]) for i in done))
        if block:
            lines += [MATCHED_TITLE, ""] + block + [""]

    category_names = {"watch", "try"} if level >= 1 else {"watch"}
    for title, is_method in ((TOOLS_TITLE, False), (METHODS_TITLE, True)):
        blocks: list[list[str]] = []
        for c in result["categories"]:
            pick = {
                grade: [i for i in c[grade] if (i["kind"] == "method") == is_method]
                for grade in ("recommended", "try", "watch")
            }
            block = grade_lines(pick, category_names, matched=False)
            done = [i for grade in ("recommended", "try", "watch") for i in pick[grade] if i["status"] == "installed"]
            if done and not is_method:
                installed += [i["id"] for i in done]
                block.append("- 설치됨: " + ", ".join(str(i["name"]) for i in done))
            if block:
                blocks.append([f"**{c['name']}**"] + block)
        if blocks:
            lines.append(title)
            for block in blocks:
                lines += [""] + block
            lines.append("")
    text = "\n".join(lines).strip() if numbers else ""
    return {"text": text, "numbers": numbers, "declinable": declinable, "installed": installed}


def render(result: dict) -> dict:
    """build_recommendations의 결과로 사람에게 보일 목록 글(마크다운)과 번호표를 만든다.

    번호 n은 numbers[n-1]. declinable은 보여 줬는데 안 고르면 거절로 적을 것, installed는 "설치됨"에 쓴 것.
    "이 프로젝트가 쓰는 것"이 맨 위에 오고 번호도 먼저 받는다.
    글이 TEXT_LIMIT를 넘으면 SHRINK_STEPS의 차례로 줄인다(번호는 같다).
    """
    for level in range(SHRINK_STEPS + 1):
        view = _draw(result, level)
        if len(view["text"]) <= TEXT_LIMIT:
            break
    return view


def record(
    project: Path,
    entries: list[dict],
    categories: list[dict],
    chosen: list[str],
    accepted: list[str],
    declined: list[str],
    today: str,
    matched: dict[str, list[str]] | None = None,
) -> Path:
    """고른 것과 고르지 않은 것을 지난 선택 파일에 더한다. 깨진 파일은 덮어쓰지 않는다.

    matched(단서가 맞은 항목)는 고른 분야 밖의 것이라도 "봤음"과 matched_shown에 적는다.
    """
    order = _ordered_categories(categories, chosen)
    known = _by_id(entries)
    unknown = [i for i in list(accepted) + list(declined) if i not in known]
    if unknown:
        raise SetupError(f"목록에 없는 id: {', '.join(unknown)}")
    both = sorted(set(accepted) & set(declined))
    if both:
        raise SetupError(f"고른 것과 고르지 않은 것에 둘 다 있다: {', '.join(both)}")

    path = Path(project) / STATE_FILE
    if path.exists():
        state, warning = load_state(project)
        if warning:
            raise SetupError(f"지난 선택 파일({path})이 깨져 있어 쓰지 않았다. 파일을 지우거나 옮긴 뒤 다시 실행한다")
    else:
        state = empty_state()

    state["categories"] = [c["id"] for c in order if c["group"] == "project"]
    for i in accepted:
        state["decisions"][i] = "accepted"
    for i in declined:
        state["decisions"][i] = "declined"
    for rows in _placed(entries, order).values():
        for e in rows:
            state["seen"][e["id"]] = e.get("verdict")
    for i in matched or {}:
        if i in known and known[i].get("verdict") != "rejected":
            state["seen"][i] = known[i].get("verdict")
            if i not in state["matched_shown"]:
                state["matched_shown"].append(i)
    state["updated"] = today

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _ids(text: str | None) -> list[str]:
    return [part.strip() for part in (text or "").split(",") if part.strip()]


def _print(data) -> None:
    print(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


def main(argv: list[str] | None = None, runner=subprocess.run) -> int:
    parser = argparse.ArgumentParser(description="세팅 명령의 추천 목록, 까는 법, 지난 선택 기록")
    parser.add_argument("--catalog", type=Path, default=CATALOG_DIR, help="목록 폴더")
    commands = parser.add_subparsers(dest="command", required=True)

    look = commands.add_parser("scan", help="프로젝트 훑어보기 (읽기만 함)")
    look.add_argument("--project", type=Path, required=True)
    look.add_argument("--all", action="store_true", help="지난번에 거절했거나 본 것도 다시 묻는 것으로 센다")

    recommend = commands.add_parser("recommend", help="추천 목록 (읽기만 함)")
    recommend.add_argument("--project", type=Path, required=True)
    recommend.add_argument("--categories", help="고른 프로젝트 종류 (쉼표로). 안 주면 지난 선택, 빈 값이면 공통 분야만")
    recommend.add_argument("--all", action="store_true", help="지난번에 거절했거나 본 것도 다시 묻는다")
    recommend.add_argument("--no-installed-check", action="store_true", help="설치 여부를 확인하지 않는다")

    detail = commands.add_parser("details", help="고른 항목의 까는 법 (읽기만 함)")
    detail.add_argument("--ids", default="")

    write = commands.add_parser("record", help="고른 것과 고르지 않은 것을 적는다")
    write.add_argument("--project", type=Path, required=True)
    write.add_argument("--categories", default="")
    write.add_argument("--accepted", default="")
    write.add_argument("--declined", default="")

    args = parser.parse_args(argv)

    categories, entries, errors = catalog._load(args.catalog)
    if errors:
        for line in errors:
            print(line)
        print(f"목록에 문제 {len(errors)}개. 세팅을 멈췄다")
        return 1

    try:
        if args.command == "details":
            _print(details(entries, _ids(args.ids)))
            return 0

        found = scan.scan_project(args.project)
        matched = matched_entries(entries, found)

        if args.command == "record":
            today = datetime.date.today().isoformat()
            path = record(
                args.project, entries, categories, _ids(args.categories), _ids(args.accepted), _ids(args.declined), today,
                matched,
            )
            _print({"written": str(path)})
            return 0

        warnings: list[str] = []
        state, warning = load_state(args.project)
        if warning:
            warnings.append(warning)

        if args.command == "scan":
            # 설치 여부는 확인하지 않는다(recommend에서만). 그래서 깔린 것도 matches에 들 수 있다
            hits = build_recommendations(entries, categories, [], state, None, args.all, matched)["matched"]
            asked = [i for i in hits if i["ask"]]
            _print({
                "previous_categories": list(state.get("categories", [])),
                "warnings": warnings + found["warnings"],
                "existing": found["existing"],
                "truncated": found["truncated"],
                "categories": category_clues(categories, found),
                "matches": [{k: i[k] for k in ("id", "name", "verdict", "kind", "clues")} for i in asked[:MATCH_LIMIT]],
                "match_count": len(asked),
                "summary": found["summary"],
            })
            return 0
        if args.categories is None:
            project_ids = [c["id"] for c in categories if c["group"] == "project"]
            chosen = [c for c in state["categories"] if c in project_ids]
            gone = [c for c in state["categories"] if c not in project_ids]
            if gone:
                warnings.append(f"지난 선택의 분야 중 지금 없는 것은 뺐다: {', '.join(map(str, gone))}")
        else:
            chosen = _ids(args.categories)
        installed = None
        if not args.no_installed_check:
            installed = installed_plugins(args.project, runner)
            if installed is None:
                warnings.append(CHECK_FAILED)
        # 훑으면서 생긴 경고는 scan에서 이미 보였으므로 다시 내지 않는다
        result = build_recommendations(entries, categories, chosen, state, installed, args.all, matched)
        _print({
            "previous_categories": result["previous_categories"],
            "chosen": result["chosen"],
            "warnings": warnings,
            **render(result),
        })
        return 0
    except SetupError as error:
        print(error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
