# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 이 저장소가 하는 일

클로드(Claude Code)를 효율적으로 쓰는 방법을 정리하고, 이 저장소에서 실제로 그 방법대로 일한다. 여기서 써 보고 효과가 확인된 설정과 방법은 다른 프로젝트에 그대로 가져다 쓸 수 있는 형태로 남긴다.

## 일하는 원칙

- **글로만 적지 않는다.** 문서에 쓴 방법은 이 저장소 작업에 직접 적용해 보고, 해 본 결과(잘 된 점, 안 된 점)를 같이 적는다.
- **옮겨 쓸 수 있게 만든다.** 설정·스킬·훅을 만들 때는 어디에 두는 것인지 밝힌다.
  - 모든 프로젝트 공통: `~/.claude/` 아래 (`CLAUDE.md`, `settings.json`, `skills/`, `agents/`, `commands/`)
  - 프로젝트 하나에만: 그 프로젝트의 `CLAUDE.md`, `.claude/settings.json`, `.claude/skills/` 등
- **근거 없는 팁은 적지 않는다.** 공식 문서 링크나 이 저장소에서 해 본 결과를 근거로 단다.
- 글쓰기는 사용자 전역 규칙(`~/.claude/CLAUDE.md`)을 따른다: 쉬운 한국어, 결론 먼저, 짧은 예시.

## 폴더 구조

```
docs/               방법 정리. 주제마다 한 파일 (형식은 docs/README.md)
templates/global/   ~/.claude/ 에 복사해 쓸 설정
templates/project/  다른 프로젝트 최상위에 복사해 쓸 설정 (CLAUDE.md, .claude/ 등)
```

- 정리 글은 `docs/`에, 그대로 가져다 쓸 설정 파일은 `templates/`에 둔다. 글에서는 설정 파일로 링크만 건다.
- 폴더는 실제로 필요해질 때 늘린다. 미리 빈 폴더를 만들어 두지 않는다.

## 현재 상태

2026-12-04 기준 폴더 구조와 각 폴더 안내(README)만 있고, 정리된 주제는 아직 없다. 자주 쓰는 명령이나 검사 방법이 생기면 이 파일에 추가한다.
