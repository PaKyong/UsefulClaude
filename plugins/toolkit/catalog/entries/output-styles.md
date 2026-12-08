---
id: output-styles
name: 출력 방식 (/output-style로 답의 길이와 말투 정하기)
kind: method
categories: [claude-config]
verdict: try
evidence: official
summary: "더 짧게 답해 줘", "왜 그렇게 했는지도 설명해 줘"를 매번 말하는 대신, 세션 내내 답하는 방식을 한 번에 정해 두는 기본 기능. 들어 있는 네 가지 중에 고르거나 직접 써서 만든다
start: `/output-style`만 쳐서 나오는 목록에서 고른다. 예: 답이 길다고 느끼면 `/output-style concise`
sources:
  - https://code.claude.com/docs/en/output-styles.md
  - https://code.claude.com/docs/en/features-overview.md
  - https://code.claude.com/docs/en/commands.md
  - https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/explanatory-output-style
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/learning-output-style
checked: 2026-12-07
---

## 무엇인가

출력 방식(output style)은 클로드가 한 세션 안에서 모든 답에 적용하는 역할, 말투, 형식의 묶음이다. 기본 기능이라 깔 것이 없다.

처음에는 아무 방식도 고르지 않은 상태(Default)다. 그 밖에 네 가지가 들어 있다.

| 이름 | 달라지는 것 | 맞는 때 |
|---|---|---|
| Proactive | 사소한 것은 묻지 않고 적당히 가정해서 바로 일한다 | 묻는 것이 많다고 느낄 때 |
| Concise | 결과부터 말하고 머리말, 과정 설명, 마무리 요약을 뺀다 | 답이 길다고 느낄 때 |
| Explanatory | 코드를 쓰면서 왜 그렇게 했는지를 짧은 설명 칸(Insight)으로 덧붙인다 | 낯선 코드를 익힐 때 |
| Learning | 설명도 하고, 판단이 필요한 몇 줄은 비워 두고 나에게 써 보라고 한다 | 손으로 익히고 싶을 때 |

바꾸는 법:

```
/output-style concise
```

`/output-style`만 치면 고를 수 있는 목록이 나온다(v2.1.269부터). `/config`의 "Output style"에서 골라도 된다. 이렇게 고른 것은 그 프로젝트의 내 개인 설정 파일(`.claude/settings.local.json`)에 저장된다. 모든 프로젝트의 기본으로 삼으려면 `~/.claude/settings.json`에 직접 적는다.

```json
{ "outputStyle": "Concise" }
```

직접 만들 수도 있다. 파일 하나를 쓰면 된다.

- 모든 프로젝트에서: `~/.claude/output-styles/이름.md`
- 프로젝트 하나에만: `.claude/output-styles/이름.md`

```markdown
---
name: Diagrams first
description: Lead every explanation with a diagram
keep-coding-instructions: true
---
When explaining code, architecture, or data flow, start with a Mermaid diagram, then explain in prose.
```

[CLAUDE.md](claude-md-writing.md)와 무엇이 다른가. 공식 문서의 구분은 이렇다. CLAUDE.md에는 클로드가 **알아야 할 것**(프로젝트의 사실과 규칙)을 적고, 출력 방식은 클로드가 **어떻게 답할지**를 정한다. CLAUDE.md는 늘 실리고, 출력 방식은 한 번에 하나만 켜지며 언제든 바꿀 수 있다.

## 언제 쓰나

공식 문서의 기준: "더 짧게", "더 설명해 줘", "이 형식으로 답해 줘"를 되풀이해서 말하고 있을 때.

직접 만드는 쪽은 클로드를 코딩이 아닌 다른 일(글쓰기 도우미, 데이터 분석가)로 쓰고 싶을 때도 맞는다고 문서가 적는다.

## 왜 이렇게 판단했나

**써 볼 만함.** 공식 기본 기능이고 들어 있는 방식을 고르는 것은 명령 하나라 지금 써 봐도 된다. 다만 근거가 공식 문서뿐이다.

- 공식 문서의 "설정을 차례로 늘려 가는 순서" 표에서 CLAUDE.md 바로 다음에 나온다.
- Anthropic 직원의 글(Michael Segner, 2026년 6월)은 직접 만든 출력 방식이 기본 안내문의 일부를 빼 버릴 수 있으니 들어 있는 방식부터 써 보라고 한다.
- 직접 써 본 사람의 글은 찾지 못했다. 조사 도중 검색 한도에 걸려서 이 항목은 더 찾아보지 못함.
- 클로드 코드의 판에 따라 들어 있는 방식이 바뀌어 온 흔적이 있다(아래 "비슷한 것"의 플러그인 참고). 지금의 네 가지가 그대로 갈지는 지켜봐야 한다.

## 조심할 점

- **직접 만든 방식은 클로드 코드의 코딩 안내문 일부를 빼고 들어간다.** 변경 범위를 어떻게 잡을지, 작업을 어떻게 확인할지 같은 기본 지시가 빠진다. 말투만 바꾸고 코딩은 그대로 시키려면 파일 맨 위에 `keep-coding-instructions: true`를 꼭 적는다. 들어 있는 네 가지는 기본 지시를 그대로 두고 덧붙이는 방식이라 이 걱정이 없다.
- **부탁이지 강제가 아니다.** 반드시 일어나야 하는 일은 훅으로 한다.
- **서브에이전트(떼어 맡기는 일꾼)에게는 적용되지 않는다.** 일꾼은 자기 안내문으로 돈다. 예외로, 지금 대화를 그대로 복사해 띄우는 일꾼(fork)에게는 적용된다. 일꾼이 쓰는 글에도 같은 규칙을 적용하려면 CLAUDE.md에 적는 쪽이 맞다.
- **설정 파일에 적을 때는 대소문자를 맞춘다.** `Concise`가 맞고 `concise`라고 적으면 조용히 기본 상태로 돈다. (`/output-style` 명령은 대소문자를 가리지 않는다.)
- Explanatory와 Learning은 답이 길어져서 출력 토큰이 더 든다. Concise는 반대다.
- Proactive는 권한 방식을 바꾸지 않는다. 권한 확인 창은 전과 똑같이 뜬다.
- 방식 파일을 새로 만들거나 고쳤으면 클로드 코드를 다시 켜야 읽힌다.

## 비슷한 것

- 목록의 [CLAUDE.md 짧게 쓰기](claude-md-writing.md): 프로젝트의 사실과 규칙은 그쪽.
- 시작할 때 붙이는 `--append-system-prompt`: 기본 안내문에서 아무것도 빼지 않고 덧붙이기만 한다. 스크립트로 돌릴 때 쓴다.
- 공식 플러그인 `explanatory-output-style`, `learning-output-style`: 세션을 시작할 때마다 훅으로 안내문을 끼워 넣어서 Explanatory, Learning 방식을 흉내 낸다. 플러그인 설명에는 "없어진(또는 나오지 않은) 출력 방식을 되살린 것"이라고 적혀 있다. 그런데 지금 공식 문서에는 두 방식이 기본으로 들어 있다. 기본 기능과 겹치므로 깔 필요가 없다.
