#!/usr/bin/env python3
"""설정 틀(권한 규칙)을 기존 설정 파일에 합친다. 없는 규칙만 더하고, 나머지는 그대로 둔다.

쓰는 법: merge_settings.py <틀> <대상 설정 파일> [--dry-run] [--yes]

허용 목록(allow)이 든 틀은 사람이 터미널에서 직접 실행해 y를 칠 때만 쓴다.
이 검사는 벽이 아니라 실수 막기다. 클로드의 명령 실행은 보통 터미널이 아니라서 여기서 막히지만,
다른 방법으로 감싸면 지나갈 수 있다. 그다음으로 막는 것은 세팅 명령의 규칙과 클로드 코드의 권한 확인인데,
권한 확인은 모드에 따라 확인 창, 자동 검토, 그냥 허락으로 갈린다(README의 같은 문단 참고).

파이썬 기본 기능만 쓴다.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

RULE_LISTS = ("allow", "ask", "deny")


class MergeError(Exception):
    """합칠 수 없는 틀이나 대상. 문구는 사람에게 그대로 보여 준다."""


def _rules(data: dict, where: str) -> dict:
    permissions = data.get("permissions", {})
    if not isinstance(permissions, dict):
        raise MergeError(f"{where}의 permissions가 {{}} 꼴이 아니다")
    for key in RULE_LISTS:
        if key in permissions and not isinstance(permissions[key], list):
            raise MergeError(f"{where}의 permissions.{key}가 목록이 아니다")
    return permissions


def merge_permissions(existing: dict, template: dict) -> tuple[dict, list[str]]:
    """(합친 새 설정, 더한 규칙 목록). 원본은 바꾸지 않는다. 더한 규칙은 "deny: Read(...)" 꼴."""
    extra = [key for key in template if key != "permissions"]
    if extra:
        raise MergeError(f"틀에는 permissions만 둔다 (다른 키: {', '.join(extra)})")
    wanted = _rules(template, "틀")
    merged = copy.deepcopy(existing)
    have = _rules(merged, "대상 설정")
    added: list[str] = []
    for key in RULE_LISTS:
        for rule in wanted.get(key, []):
            current = have.setdefault(key, [])
            if rule not in current:
                current.append(rule)
                added.append(f"{key}: {rule}")
    if added:
        merged["permissions"] = have
    return merged, added


def _read_json(path: Path, what: str) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise MergeError(f"{what}({path})의 JSON 문법이 깨졌다: {error}. 고치지 않았다") from None
    if not isinstance(data, dict):
        raise MergeError(f"{what}({path})가 {{}} 꼴이 아니다. 고치지 않았다")
    return data


def main(argv: list[str] | None = None, stdin_isatty=sys.stdin.isatty, ask=input) -> int:
    parser = argparse.ArgumentParser(description="설정 틀의 권한 규칙을 기존 설정 파일에 합친다(없는 것만 더함)")
    parser.add_argument("template", type=Path, help="틀 파일")
    parser.add_argument("target", type=Path, help="대상 설정 파일 (예: .claude/settings.json)")
    parser.add_argument("--dry-run", action="store_true", help="더할 규칙만 보여 주고 쓰지 않는다")
    parser.add_argument("--yes", action="store_true", help="묻지 않고 쓴다 (허용 목록이 든 틀에는 못 쓴다)")
    args = parser.parse_args(argv)

    try:
        template = _read_json(args.template, "틀")
        existing = _read_json(args.target, "대상 설정") if args.target.exists() else {}
        merged, added = merge_permissions(existing, template)
    except (MergeError, OSError) as error:
        print(error)
        return 1

    if not added:
        print(f"더할 것이 없다: {args.target}")
        return 0
    print(f"{args.target}에 더할 규칙:")
    for line in added:
        print(f"  {line}")
    if args.dry_run:
        return 0

    has_allow = bool(template.get("permissions", {}).get("allow"))
    if has_allow and (args.yes or not stdin_isatty()):
        print("허용 목록은 터미널에서 직접 실행해 y를 쳐야 한다. 쓰지 않았다")
        return 1
    if not args.yes:
        if not stdin_isatty():
            print("--yes를 주거나 터미널에서 실행한다. 쓰지 않았다")
            return 1
        if ask("이대로 더할까요? [y/N] ").strip().lower() != "y":
            print("쓰지 않았다")
            return 0

    args.target.parent.mkdir(parents=True, exist_ok=True)
    args.target.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"규칙 {len(added)}개를 더했다: {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
