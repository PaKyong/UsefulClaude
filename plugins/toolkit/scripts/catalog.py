#!/usr/bin/env python3
"""목록(catalog)의 설명 파일을 읽고, 검사하고, 분야별 표를 만든다.

파이썬 기본 기능만 쓴다. 설명 파일의 형식은 catalog/WRITING.md에 있다.
"""
from __future__ import annotations

import json
from pathlib import Path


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
    lines = path.read_text(encoding="utf-8").splitlines()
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
