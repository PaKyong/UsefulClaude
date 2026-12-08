---
id: role-subagents
name: 역할별 서브에이전트에 스킬 붙이기
kind: method
categories: [teams]
verdict: recommended
evidence: official
summary: 프로젝트 안에 "검토 담당", "API 담당" 같은 역할별 일꾼을 파일로 만들어 두고, 역할마다 쓸 도구와 스킬을 따로 정해 주는 방법
start: `.claude/agents/이름.md`로 역할 파일을 하나 만들어 맨 위에 `description`, `tools`, `skills`를 적고, "code-reviewer에게 검토시켜"처럼 이름을 대며 일을 맡긴다
sources:
  - https://code.claude.com/docs/en/sub-agents.md
  - https://code.claude.com/docs/en/skills.md
  - https://code.claude.com/docs/en/agents.md
  - https://www.builder.io/blog/claude-agent-teams-explained-what-it-is-and-how-to-actually-use-it
  - https://dev.to/mathieu_kessler_8712ec765/claude-code-agent-teams-what-the-docs-dont-tell-you-1iae
checked: 2026-12-04
---

## 무엇인가

"한 프로젝트 안에 팀을 여럿 두고 팀마다 스킬을 다르게 주고 싶다"면 여기서 시작한다. 클로드 기본 기능이라 깔 것이 없다.

서브에이전트는 클로드가 일을 떼어 맡기는 일꾼이다. 일꾼은 자기만의 대화 공간에서 일하고, 끝나면 요약만 돌려준다. 이 일꾼을 역할별로 파일 하나씩 만들어 둘 수 있다.

- 프로젝트 하나에만: `.claude/agents/이름.md` (git에 올리면 같이 일하는 사람도 쓴다)
- 모든 프로젝트 공통: `~/.claude/agents/이름.md`

파일 맨 위에 그 역할이 쓸 수 있는 것을 적는다.

```markdown
---
name: api-developer
description: API를 팀 규칙에 맞게 구현한다. API 코드를 만들거나 고칠 때 쓴다
tools: Read, Edit, Bash, Grep
model: sonnet
skills:
  - api-conventions
  - error-handling-patterns
---
API를 구현한다. 미리 실린 스킬의 규칙을 따른다.
```

- `description`: 클로드가 "이 일은 누구에게 맡길까"를 고를 때 읽는 글이다. 꼭 적는다.
- `tools`: 이 역할이 쓸 수 있는 도구. 검토 담당이면 읽기 도구만 주는 식으로 줄인다.
- `skills`: 일꾼이 시작할 때 **내용 전체를 미리 실어 줄** 스킬(작업 안내문) 목록. 팀마다 스킬을 다르게 주는 자리가 여기다.
- `model`: 쉬운 일은 싼 모델로 돌릴 수 있다.
- 그 밖에 역할별 기억(`memory`), 따로 떼어 낸 작업 폴더(`isolation: worktree`), 역할 전용 MCP 도구(`mcpServers`)도 정할 수 있다.

"팀"이라는 묶음이 따로 있는 것은 아니다. `frontend-dev.md`, `frontend-reviewer.md`처럼 역할 파일 몇 개를 만들면 그것이 팀이다.

## 언제 쓰나

같은 종류의 일을 같은 규칙으로 되풀이해서 맡길 때. 예: 코드를 고친 뒤 "code-reviewer에게 검토시켜"라고 하거나, `claude --agent code-reviewer`로 세션 전체를 그 역할로 띄운다.

여러 글이 같은 기준을 준다. 일꾼끼리 서로 이야기할 필요가 없고 결과만 받으면 되는 일은 서브에이전트로 충분하다.

## 왜 이렇게 판단했나

**추천.** 실험 딱지가 붙지 않은 기본 기능이고, 사용자가 원하는 "역할마다 스킬 따로"를 공식 문서가 그대로 설명한다.

- 공식 문서에 `skills` 항목과 예시가 있다. 역할 파일을 한 번 만들어 두면 뒤에 나오는 [에이전트 팀](agent-teams.md)의 팀원 역할로도 다시 쓸 수 있다.
- 에이전트 팀을 다룬 글 두 곳이 모두 "대부분의 일은 서브에이전트가 맞다"고 한다. 하나는 직접 써 본 사람의 글(Mathieu Kessler)이고, 하나는 기능을 설명한 글(Builder.io)이다.
- 깔 것이 없고, 파일을 지우면 원래대로 돌아간다.

얼마나 좋아지는지를 숫자로 잰 자료는 찾지 못했다.

## 조심할 점

- **`skills`는 "미리 싣기"이지 "막기"가 아니다.** 적지 않은 스킬도 일꾼이 필요하면 찾아서 쓴다. 아예 못 쓰게 하려면 `tools`에서 `Skill`을 뺀다.
- 일꾼은 지금까지의 대화를 보지 못한다. 맡길 때 필요한 내용을 다 적어 줘야 한다.
- 항목 이름을 틀리게 적으면 오류 없이 그냥 무시된다(예: `permissionMode`의 대소문자).
- 일꾼도 사용량을 쓴다. 여럿을 한꺼번에 돌리면 그만큼 더 나간다.
- 역할 설명이 너무 많으면 클로드가 매번 읽는 글이 길어진다. 역할 설명을 다 합쳐 15,000토큰을 넘으면 시작할 때 경고가 뜬다. 두세 개로 시작한다.
- 하위 폴더에 스킬을 따로 두는 방법도 있다. `packages/web/.claude/skills/`에 둔 스킬은 그 폴더에서 일할 때만 실린다.

## 비슷한 것

- [에이전트 팀](agent-teams.md): 일꾼끼리 직접 이야기해야 할 때. 실험 기능이다.
- [동적 워크플로](dynamic-workflows.md): 일꾼 수십 명을 스크립트로 돌릴 때.
- 남이 만든 역할 파일 묶음(wshobson/agents, VoltAgent/awesome-claude-code-subagents)도 있다. 별은 많지만 품질을 확인한 글은 찾지 못했다. 직접 두세 개 써 보는 것을 먼저 권한다.
- 목록의 [superpowers](superpowers.md)에는 계획의 작업 하나마다 일꾼을 새로 띄워 맡기는 스킬이 들어 있다.
