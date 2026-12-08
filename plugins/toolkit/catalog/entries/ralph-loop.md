---
id: ralph-loop
name: ralph-loop (같은 지시를 되풀이해 혼자 끝까지 하게 하기)
kind: plugin
categories: [teams]
verdict: rejected
evidence: multiple
tried: 이 컴퓨터에 설치돼 있음. 평가는 아직 없음
summary: 클로드가 멈추려 할 때마다 같은 지시를 다시 넣어서 끝날 때까지 혼자 반복하게 하는 플러그인
install: claude plugin install ralph-loop@claude-plugins-official
grants: 클로드가 답을 마칠 때 도는 자동 실행 규칙(훅)이 생긴다. 반복이 켜져 있으면 종료를 막고 같은 지시를 다시 넣는다. 명령은 /ralph-loop 와 /cancel-ralph
scope: user
sources:
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop
  - https://www.humanlayer.dev/blog/brief-history-of-ralph
  - https://www.lesswrong.com/posts/bmNHsY5i3EoP4BAoJ/ralph-wiggum-is-bad-and-anthropic-should-fix-it
  - https://www.dreamhost.com/blog/ralph-wiggum/
  - https://www.theregister.com/2026/01/27/ralph_wiggum_claude_loops/
  - https://code.claude.com/docs/en/commands.md
checked: 2026-12-04
---

## 무엇인가

"랄프(Ralph)"는 Geoffrey Huntley라는 개발자가 알린 방법이다. 같은 지시를 클로드에게 계속 되풀이해서 넣으면, 클로드가 매번 지난번에 해 놓은 파일을 보고 조금씩 이어서 일한다는 생각이다. 사람이 자는 동안 긴 작업을 맡길 때 쓴다.

이 플러그인은 그 방법을 Anthropic이 플러그인으로 만든 것이다. 이렇게 쓴다.

```
/ralph-loop "테스트가 모두 통과할 때까지 고쳐라" --max-iterations 20 --completion-promise "DONE"
```

클로드가 답을 마치려 하면 자동 실행 규칙(훅)이 막고 같은 지시를 다시 넣는다. 클로드가 약속한 말("DONE")을 출력하거나 반복 횟수가 다 차면 멈춘다.

## 언제 쓰나

지금은 권하지 않는다. 같은 목적이면 기본 명령 `/goal`을 먼저 써 본다. `/goal`은 목표를 정해 두면 조건이 채워질 때까지 클로드가 여러 차례에 걸쳐 계속 일하는 명령이다.

## 왜 이렇게 판단했나

**비추천.** 방법 자체는 평이 좋은데, 이 플러그인은 그 방법을 제대로 옮기지 못했다는 평이 여러 곳에서 나온다.

- **원래 방법과 다르다.** 랄프의 핵심은 작은 작업 하나마다 클로드를 새로 띄워서 깨끗한 상태로 시작하는 것이다. 이 플러그인은 한 세션 안에서 계속 돌려서 대화가 쌓인다. 이 방법의 역사를 정리한 글은 플러그인이 "요점을 놓쳤다"고 하고, "알 수 없는 방식으로 죽는다"고도 했다.
- **빠져나갈 길이 없다.** 안내문이 "약속한 말을 하기 전에는 못 끝낸다"는 식이라, 불가능한 일을 맡으면 클로드가 솔직하게 "못 한다"고 말하고 멈출 방법이 없다는 비판이 있다.
- **기본 기능이 생겼다.** 공식 명령 목록에 `/goal`과 `/loop`(지시를 일정 간격으로 되풀이하는 명령)가 있다. 위 비판 글도 나중에 `/goal`이 같은 목적을 채운다고 덧붙였다.
- 좋게 본 글도 있다. 시작하기 쉽게 해 준다는 것이다. 다만 그 글도 원리가 가려진다고 했다.

Huntley 본인이 이 공식 플러그인을 어떻게 보는지는 찾지 못했다.

## 조심할 점

- **반복 횟수 기본값이 무제한이다.** `--max-iterations`를 꼭 붙인다. 안 붙이면 사용량이 끝없이 나갈 수 있다. 방법을 알린 사람의 추정으로 시간당 약 10달러가 든다.
- **끝났다는 판단이 글자 맞추기다.** 약속한 말이 한 글자라도 다르면 안 끝난다.
- **그 폴더의 모든 세션에 영향을 준다.** 반복 상태를 적어 둔 파일을 손으로 지우면 그 폴더에서 클로드가 이상해질 수 있다는 보고가 있다. 멈출 때는 `/cancel-ralph`를 쓴다.
- 이 컴퓨터에는 깔려 있다. 지울지는 사용자가 정한다. 지우는 명령: `claude plugin uninstall ralph-loop@claude-plugins-official`

## 비슷한 것

- 기본 명령 `/goal`: 조건이 채워질 때까지 계속 일하게 한다. 먼저 써 볼 것.
- 기본 명령 `/loop`: 지시를 일정 간격으로 되풀이한다.
- [랄프 방식](ralph-fresh-session.md): 작업마다 새 세션을 띄우는 원래 방법. 플러그인과 따로 정리했다.
- [/goal](goal-command.md) 설명 파일에 기본 명령 쪽의 자세한 내용이 있다.
