---
id: code-simplifier
name: code-simplifier (고친 코드를 읽기 쉽게 다듬기)
kind: plugin
categories: [quality]
verdict: rejected
evidence: official
tried: 이 컴퓨터에 설치돼 있음. 평가는 아직 없음
summary: 방금 고친 코드를 동작은 그대로 두고 읽기 쉽게 다듬는 에이전트. 지금은 기본 명령과 겹친다
install: claude plugin install code-simplifier@claude-plugins-official
grants: 코드 다듬기 전용 에이전트 하나가 생긴다. 부를 때만 동작한다
scope: user
sources:
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-simplifier
  - https://code.claude.com/docs/en/commands.md
  - https://tessl.io/blog/anthropic-open-sources-its-internal-code-simplifier-agent/
  - https://www.atcyrus.com/stories/claude-code-code-simplifier-agent-guide
checked: 2026-12-04
---

## 무엇인가

Anthropic이 내부에서 쓰던 "코드 다듬기" 에이전트를 공개한 것이다. 에이전트는 특정한 일만 맡는 보조 클로드를 말한다. 이 에이전트는 최근에 고친 코드를 다시 읽고, 하는 일은 바꾸지 않으면서 중복을 줄이고 이름과 구조를 정리한다.

내용물은 지시문 파일 하나다. 자동 실행 규칙(훅)이나 바깥 연결은 없다.

## 언제 쓰나

지금은 따로 깔 이유를 찾기 어렵다. 같은 일을 하는 기본 명령 `/simplify`가 있다.

## 왜 이렇게 판단했나

**비추천.** 기본 기능과 겹치고, 관리가 멈춰 있다.

- 기본 명령 `/simplify`가 바뀐 코드를 보고 정리할 곳을 찾아 고친다. 이 컴퓨터의 명령 목록에도 있다. 공식 명령 문서에도 올라 있는데, 조사할 때 문서 뒷부분이 요약으로만 읽혀서 문서의 정확한 설명 문장은 확인하지 못함.
- 플러그인 저장소의 변경 기록이 두 번뿐이다(2026년 1월에 추가, 2월에 라이선스 파일). 그 뒤로 고쳐지지 않았다.
- 공개 당시 기사에 개발자들의 반응이 실려 있다. "결국 지시문 하나를 나눠 준 것", "코드를 쓰고 또 다듬느라 토큰(AI 사용량)을 두 번 쓴다"는 것이다.
- 좋게 본 글도 하나 있지만 자기 제품을 파는 회사의 글이라 무게를 낮춰 봤다. 그 글도 바뀐 내용은 꼭 직접 확인하라고 한다.

기본 명령과 이 플러그인을 직접 비교한 독립된 글은 찾지 못했다. 겹친다는 판단은 공식 명령 문서와 이 컴퓨터의 명령 목록을 보고 내린 것이다.

## 조심할 점

- 다듬은 뒤에 코드가 깨졌다는 후기가 기사에 인용돼 있다(원래 글은 열어 보지 못함). 다듬기를 시키면 테스트를 다시 돌려야 한다.
- 이 컴퓨터에는 깔려 있다. 지울지는 사용자가 정한다. 지우는 명령: `claude plugin uninstall code-simplifier@claude-plugins-official`

## 비슷한 것

- 기본 명령 `/simplify`: 이것을 쓰면 된다.
- 기본 명령 `/code-review`: 다듬기가 아니라 버그를 찾는다.
