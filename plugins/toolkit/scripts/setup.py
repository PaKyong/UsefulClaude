#!/usr/bin/env python3
"""세팅 명령(/toolkit:setup)이 부르는 스크립트. 판단이 필요 없는 일만 한다.

- recommend: 고른 분야와 공통 분야의 추천 목록을 JSON으로 찍는다(읽기만 함). --expand <분야>는 그 분야의 지켜보기를 한 줄 설명까지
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


class SetupError(Exception):
    """세팅을 이어갈 수 없는 입력. 문구는 사람에게 그대로 보여 준다."""


def empty_state() -> dict:
    return {"categories": [], "decisions": {}, "seen": {}}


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
    state.update({k: data[k] for k in ("categories", "decisions", "seen") if k in data})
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


def _status(e: dict, state: dict, installed: bool | None, show_all: bool) -> tuple[str, bool]:
    decision = state["decisions"].get(e["id"])
    before = state["seen"].get(e["id"])
    if installed:
        return "installed", False
    if decision == "accepted" and installed is False:
        return "pending", True
    if decision == "accepted":
        return "accepted", show_all
    if before is not None and before != "recommended" and e.get("verdict") == "recommended":
        return "upgraded", True
    if decision == "declined":
        return "declined", show_all
    if before is None:
        return "new", True
    return "seen", show_all


def _item(e: dict, state: dict, installed_set: set[str] | None, show_all: bool, full: bool = True) -> dict:
    pid = plugin_id(e.get("install", ""))
    installed = None if pid is None or installed_set is None else pid in installed_set
    status, ask = _status(e, state, installed, show_all)
    if not full and status != "pending":
        # 접어 두는 지켜보기: 세팅 명령은 개수만 센다. 깔린 것은 "[설치됨]" 줄에 이름을 쓴다.
        short = {"id": e["id"], "status": status, "ask": ask, "installed": installed}
        if status == "installed":
            short["name"] = e.get("name")
        return short
    return {
        "id": e["id"],
        "name": e.get("name"),
        "kind": e.get("kind"),
        "summary": e.get("summary"),
        "evidence": e.get("evidence"),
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
    full_watch: bool = False,
) -> dict:
    """분야마다 추천과 지켜보기. 지켜보기는 full_watch가 아니면 짧은 꼴(한 줄 설명은 expand_watch로)."""
    order = _ordered_categories(categories, chosen)
    placed = _placed(entries, order)
    shown = []
    for c in order:
        rows = sorted(placed[c["id"]], key=lambda e: str(e.get("name", "")).lower())
        recommended = [_item(e, state, installed, show_all) for e in rows if e.get("verdict") == "recommended"]
        watch = [
            _item(e, state, installed, show_all, full=full_watch) for e in rows if e.get("verdict") != "recommended"
        ]
        shown.append({"id": c["id"], "name": c["name"], "group": c["group"], "recommended": recommended, "watch": watch})
    return {
        "previous_categories": list(state.get("categories", [])),
        "chosen": [c["id"] for c in order if c["group"] == "project"],
        "warnings": [],
        "categories": shown,
    }


def expand_watch(
    entries: list[dict],
    categories: list[dict],
    chosen: list[str],
    state: dict,
    installed: set[str] | None,
    show_all: bool,
    category_id: str,
) -> dict:
    """한 분야의 지켜보기를 한 줄 설명까지. 자리 나누기는 build_recommendations와 같다."""
    result = build_recommendations(entries, categories, chosen, state, installed, show_all, full_watch=True)
    for c in result["categories"]:
        if c["id"] == category_id:
            return {"category": {"id": c["id"], "name": c["name"]}, "watch": c["watch"]}
    names = ", ".join(c["id"] for c in result["categories"])
    raise SetupError(f"펼칠 수 없는 분야: {category_id}. 이번에 펼칠 수 있는 것: {names}")


def record(
    project: Path,
    entries: list[dict],
    categories: list[dict],
    chosen: list[str],
    accepted: list[str],
    declined: list[str],
    today: str,
) -> Path:
    """고른 것과 고르지 않은 것을 지난 선택 파일에 더한다. 깨진 파일은 덮어쓰지 않는다."""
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

    recommend = commands.add_parser("recommend", help="추천 목록 (읽기만 함)")
    recommend.add_argument("--project", type=Path, required=True)
    recommend.add_argument("--categories", help="고른 프로젝트 종류 (쉼표로). 안 주면 지난 선택, 빈 값이면 공통 분야만")
    recommend.add_argument("--all", action="store_true", help="지난번에 거절했거나 본 것도 다시 묻는다")
    recommend.add_argument("--no-installed-check", action="store_true", help="설치 여부를 확인하지 않는다")
    recommend.add_argument("--expand", help="이 분야의 지켜보기만 한 줄 설명까지 찍는다 (분야 id 하나)")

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

        if args.command == "record":
            today = datetime.date.today().isoformat()
            path = record(
                args.project, entries, categories, _ids(args.categories), _ids(args.accepted), _ids(args.declined), today
            )
            _print({"written": str(path)})
            return 0

        warnings: list[str] = []
        state, warning = load_state(args.project)
        if warning:
            warnings.append(warning)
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
        if args.expand is not None:
            _print(expand_watch(entries, categories, chosen, state, installed, args.all, args.expand))
            return 0
        result = build_recommendations(entries, categories, chosen, state, installed, args.all)
        result["warnings"] = warnings
        _print(result)
        return 0
    except SetupError as error:
        print(error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
