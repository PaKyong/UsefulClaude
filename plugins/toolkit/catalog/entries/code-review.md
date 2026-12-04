---
id: code-review
name: code-review (플러그인)
kind: plugin
categories: [quality]
verdict: rejected
evidence: official
tried: 이 컴퓨터에 설치돼 있음. 평가는 아직 없음
summary: GitHub에 올린 변경 요청(PR)을 에이전트 여럿이 나눠 검토하는 명령. 지금은 기본 명령과 겹친다
install: claude plugin install code-review@claude-plugins-official
grants: /code-review:code-review 명령이 생긴다. 부를 때만 동작한다
scope: user
sources:
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-review
  - https://code.claude.com/docs/en/commands.md
  - https://github.com/anthropics/claude-code/issues/69232
  - https://designrevision.com/blog/claude-code-code-review
  - https://news.ycombinator.com/item?id=48295884
checked: 2026-12-04
---

## 무엇인가

Anthropic이 만든 코드 검토 플러그인이다. 명령 하나가 생기고, 그 명령을 부르면 에이전트 네 개가 동시에 변경 내용을 본다. 둘은 프로젝트 규칙(CLAUDE.md)을 지켰는지, 하나는 버그가 있는지, 하나는 그 코드의 지난 변경 기록을 본다. 확신이 낮은 지적(100점 중 80점 미만)은 걸러 낸다. 자동으로 도는 것은 없다.

GitHub에 올린 변경 요청(PR)을 대상으로 하고, GitHub 명령줄 도구(`gh`)를 쓴다.

## 언제 쓰나

지금은 따로 깔 이유를 찾기 어렵다. 클로드에 같은 이름의 기본 명령 `/code-review`가 들어 있기 때문이다.

## 왜 이렇게 판단했나

**비추천.** 나쁜 도구라서가 아니라 깔지 않아도 되는 도구라서다.

- 공식 명령 목록에 기본 명령 `/code-review`(줄여서 `/review`)가 있다. 올리지 않은 변경도 볼 수 있고, 찾은 문제를 바로 고치는 옵션(`--fix`)과 PR에 댓글로 다는 옵션(`--comment`)이 있다. 플러그인보다 하는 일이 넓다.
- 이름이 같아서 헷갈린다. 이 컴퓨터에서도 `code-review`(기본)와 `code-review:code-review`(플러그인)가 둘 다 보인다. 같은 문제를 제기한 사용자 글이 있었는데 "고칠 계획 없음"으로 닫혔다.
- 다른 사람들의 평은 엇갈린다. 한 글은 "시작점으로 가장 좋다"고 했고, 해커뉴스의 한 댓글은 "검토 방법이 너무 많이 겹친다. 그냥 클로드에게 검토해 달라고 해도 충분하다"고 했다.

근거를 `official`로 적은 것은 만든 곳과 기본 명령의 존재가 공식 자료로 확인된다는 뜻이다. 독립된 평은 적었고, 지적이 얼마나 정확한지 잰 자료는 찾지 못했다.

## 조심할 점

- 이미 깔려 있다면 `/code-review`를 쳤을 때 어느 쪽이 도는지 헷갈릴 수 있다. 플러그인 쪽은 `/code-review:code-review`다.
- 이 컴퓨터에는 깔려 있다. 지울지는 사용자가 정한다. 지우는 명령: `claude plugin uninstall code-review@claude-plugins-official`

## 비슷한 것

- 기본 명령 `/code-review`: 이것을 쓰면 된다.
- [superpowers](superpowers.md)의 검토 스킬: 작업을 마칠 때 새 에이전트에게 검토를 맡긴다.
- [security-guidance](security-guidance.md): 보안 문제만 자동으로 본다.
