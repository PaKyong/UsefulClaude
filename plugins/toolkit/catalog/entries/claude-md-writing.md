---
id: claude-md-writing
name: CLAUDE.md 짧게 쓰기 (/init으로 시작해서 덜어 내기)
kind: method
categories: [claude-config]
verdict: recommended
evidence: official
summary: 세션마다 클로드가 읽는 프로젝트 안내문(CLAUDE.md)에 코드만 봐서는 알 수 없는 것만 200줄 안쪽으로 적고, 나머지는 규칙 파일·스킬·훅으로 옮기는 방법
start: 프로젝트에서 `/init`을 쳐서 첫 판을 만들고, 읽어 보면서 코드만 봐서는 알 수 없는 줄만 남기고 지운다
sources:
  - https://code.claude.com/docs/en/memory.md
  - https://code.claude.com/docs/en/best-practices.md
  - https://code.claude.com/docs/en/features-overview.md
  - https://code.claude.com/docs/en/context-window.md
  - https://code.claude.com/docs/en/commands.md
  - https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more
  - https://www.humanlayer.dev/blog/writing-a-good-claude-md
  - https://dev.to/jessyt/5-token-saving-habits-from-3-months-with-claude-code-41mh
  - https://daleseo.com/claude-code-claude-md/
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management
checked: 2026-12-07
---

## 무엇인가

클로드를 처음 다듬는다면 여기서 시작한다. 공식 문서도 "처음이면 CLAUDE.md부터, 나머지는 필요해질 때 하나씩"이라고 적는다. 기본 기능이라 깔 것이 없다.

클로드는 세션을 새로 열 때마다 프로젝트에 대해 아무것도 모르는 채로 시작한다. `CLAUDE.md`는 그때마다 클로드가 읽는 안내문이다. 프로젝트 최상위에 두면 그 프로젝트에서, `~/.claude/CLAUDE.md`에 두면 모든 프로젝트에서 읽힌다. (팀과 나눌 것과 나만 쓸 것을 가르는 법은 [팀과 설정 같이 쓰기](team-shared-config.md)에 있다.)

요령은 하나다. **코드를 읽어서는 알 수 없는 것만, 짧게 적는다.** 이 파일은 일과 상관이 있든 없든 매번 통째로 실리기 때문에, 한 줄 한 줄이 클로드의 주의를 조금씩 가져간다.

공식 문서가 넣으라는 것:

- 일이 제대로 됐는지 확인하는 명령. 테스트, 타입 검사, 린트(코드 규칙 검사), 테스트 파일 하나만 돌리는 법
- 코드가 헷갈리게 생긴 곳. 예: 곳곳에 있지만 새 코드에서는 따라 하면 안 되는 옛 방식
- 저장소에 적혀 있지 않은 결정. 예: 배포는 어떻게 하는지
- 이미 두 번 바로잡아 준 것

빼라는 것: 폴더 구조나 설계 설명처럼 클로드가 저장소를 읽으면 아는 것.

공식 문서의 본보기는 이 정도 길이다.

```markdown
# Commands
- Install: pnpm install
- Run one test file: pnpm vitest run path/to/file.test.ts
- Typecheck: pnpm tsc --noEmit

# Conventions
- Use the error helpers in src/lib/errors.ts, never throw raw strings
- src/legacy/ is still live but don't copy its patterns into new code

# Gotchas
- Integration tests need DATABASE_URL set, see .env.example
```

처음부터 손으로 쓸 필요는 없다. 기본 명령이 도와준다.

| 명령 | 해 주는 일 |
|---|---|
| `/init` | 코드를 훑어서 첫 판을 만든다. 이미 파일이 있으면 덮어쓰지 않고 고칠 점을 제안한다. 그 뒤에 할 일은 대부분 줄을 지우는 것이다 |
| `/memory` | 지금 읽히는 안내문 파일 목록을 보여 주고, 골라서 편집기로 연다 |
| `/context all` | 파일이 정말 실렸는지 "Memory files" 목록에서 확인한다 |
| `/doctor` | 코드에서 알 수 있는 내용(폴더 구조, 의존성 목록 등)을 덜어 내자고 제안한다 |
| `/doctor prompt-audit` | 없는 파일을 가리키는 줄, 서로 어긋나는 지시, 옛 모델에 맞춰 쓴 지시를 찾아 고칠 안을 보여 준다. 내가 시키기 전에는 파일을 바꾸지 않는다 (v2.1.283부터) |

파일이 길어지면 내용을 성격에 맞는 자리로 옮긴다.

| 이런 내용이면 | 여기에 둔다 | 언제 실리나 |
|---|---|---|
| 어떤 일을 하든 알아야 하는 사실 | `CLAUDE.md` | 세션마다 |
| 한 폴더나 한 종류의 파일에만 해당하는 규칙 | `.claude/rules/이름.md`에 쓰고 맨 위에 `paths:`로 대상 파일을 적는다. 또는 그 폴더 안에 `CLAUDE.md`를 따로 둔다 | 클로드가 그 파일을 읽거나 고칠 때 |
| 배포 순서처럼 여러 단계인 절차 | 스킬([내 스킬 만들기](custom-skills.md)) | 부르거나 필요할 때 |
| 예외 없이 지켜야 하는 것 | 훅([검사 수단 주기](check-loop.md))이나 금지 규칙([권한 설정 틀](permission-template.md)) | 클로드의 판단과 상관없이 항상 |
| 답의 길이나 말투 | 출력 방식(`/output-style`) | 세션마다 |

대상 파일을 정한 규칙 파일은 이렇게 생겼다.

```markdown
---
paths:
  - "src/api/**/*.ts"
---
- 요청 본문은 src/api/schemas/ 의 스키마로 검사한다
```

### 클로드가 스스로 적는 기억

`CLAUDE.md`는 내가 쓰는 것이고, 따로 클로드가 스스로 적어 두는 기억(auto memory)이 있다. 기본으로 켜져 있다. 내가 바로잡아 준 것이나 취향을 클로드가 골라서 `~/.claude/projects/<프로젝트>/memory/` 아래에 적고, 그 목록 파일(`MEMORY.md`)의 앞 200줄 또는 25KB까지를 세션을 시작할 때 읽는다. "pnpm을 쓴다고 기억해 둬"라고 하면 여기에 적힌다. `CLAUDE.md`에 넣고 싶으면 "CLAUDE.md에 추가해 줘"라고 따로 말한다. 무엇이 적혔는지 보거나 끄는 것은 `/memory`에서 한다.

## 언제 쓰나

- 프로젝트에서 클로드를 처음 켤 때: `/init`으로 만들고, 읽어 보면서 줄인다.
- 그 뒤로는 일이 생길 때만 한 줄씩 더한다. 공식 문서의 기준: 클로드가 같은 실수를 두 번째 했을 때, 지난 세션에 했던 설명을 또 치고 있을 때, 새 팀원에게도 똑같이 알려 줘야 할 내용일 때.

## 왜 이렇게 판단했나

**추천.** 공식 문서 두 곳이 같은 말을 하고, 직접 써 본 사람들의 글도 "짧게"로 모인다. 드는 것은 파일 하나다.

- 공식 기억 문서는 파일 하나에 200줄 아래를 권한다. 길수록 자리를 더 차지하고 덜 지켜진다고 적는다. 공식 권장 사항 문서도 "CLAUDE.md는 짧게"를 따로 한 절로 다룬다.
- Anthropic 직원이 쓴 글(Michael Segner, 2026년 6월)도 같은 구분을 한다. 사실은 CLAUDE.md, 파일에 딸린 규칙은 규칙 파일, 절차는 스킬, 반드시 일어나야 하는 일은 훅.
- HumanLayer라는 회사의 글(Kyle, 2025년 11월)은 자기 회사의 최상위 CLAUDE.md가 60줄이 안 된다고 적었다. 또 클로드 코드가 주고받는 내용을 직접 들여다봤더니, CLAUDE.md 내용에 "지금 일과 상관없을 수도 있다"는 말이 덧붙어 전달되더라고 했다. 그래서 모든 일에 해당하지 않는 내용이 많을수록 통째로 무시되기 쉽다는 것이 이 글의 설명이다. 1년 전 글이라 지금도 그렇게 전달되는지는 확인하지 못함. 회사 홍보 글이고 일부 숫자는 공개하지 않은 자체 분석이라 무게를 낮춰 봤다.
- 석 달 써 본 사람의 글(JessYT)은 CLAUDE.md가 1,000줄을 넘겼다가 지금은 80줄쯤으로 줄였다고 적었다. 드물게 쓰는 내용은 옆 파일로 뺐다. 줄여서 얼마나 나아졌는지 잰 숫자는 없다.
- 한국어 글(Dale Seo)도 200줄 안쪽, `/init`으로 시작, 규칙 파일로 나누기를 권한다. 공식 문서를 풀어 쓴 글이라 따로 센 근거로 보지는 않았다.

출처끼리 엇갈리는 점이 하나 있다. HumanLayer의 글은 `/init`으로 자동 생성하지 말고 한 줄씩 직접 쓰라고 한다. 공식 문서는 `/init`으로 첫 판을 만들고 줄여 나가라고 한다. 공식 쪽을 따랐다. 두 쪽 다 "남기는 줄은 사람이 골라야 한다"는 점은 같고, 처음 쓰는 사람에게는 빈 파일보다 지울 것이 있는 첫 판이 쉽기 때문이다.

짧게 쓰면 얼마나 더 잘 지키는지를 숫자로 비교한 자료는 찾지 못했다.

## 조심할 점

- **CLAUDE.md는 부탁이지 강제가 아니다.** 공식 문서의 표현으로는 "지침이고, 클로드는 지침이 맞지 않는다고 판단할 수 있다." 한 번도 어기면 안 되는 것은 훅이나 금지 규칙으로 옮긴다.
- **"중요", "반드시"를 덧붙여도 해결되지 않는다.** 공식 문서는 줄이 계속 무시되면 파일이 너무 길거나, 그 줄이 훅으로 가야 할 규칙이라는 신호라고 한다.
- **서로 어긋나는 지시가 있으면 클로드가 아무 쪽이나 고른다.** 전역 파일, 프로젝트 파일, 하위 폴더 파일, 규칙 파일을 가끔 같이 읽어 본다.
- **`@경로`로 다른 파일을 끌어오는 것은 줄이는 방법이 아니다.** 끌어온 파일도 같이 실린다. 정리에는 좋지만 자리는 그대로 든다.
- **하위 폴더의 CLAUDE.md와 대상 파일을 정한 규칙은 대화가 요약되면 같이 사라진다.** 클로드가 그 파일을 다시 만질 때 다시 실린다. 요약 뒤에도 꼭 남아야 하는 규칙은 최상위 CLAUDE.md에 둔다.
- **전역 파일(`~/.claude/CLAUDE.md`)은 모든 프로젝트에 실린다.** 프로젝트 파일보다 더 짧아야 한다.
- **스스로 적는 기억은 이 컴퓨터에만 있다.** 다른 컴퓨터나 클라우드 세션으로 넘어가지 않는다. 무엇을 적을지는 클로드가 고르므로, 가끔 `/memory`로 열어 틀리거나 낡은 것을 지운다.
- 사람에게만 남기는 메모는 `<!-- 이렇게 -->` 주석으로 쓰면 클로드에게 전달되지 않아서 자리를 차지하지 않는다.

## 비슷한 것

- 목록의 [팀과 설정 같이 쓰기](team-shared-config.md): 이 파일을 git에 올려 나누는 법, 개인용 `CLAUDE.local.md`.
- 목록의 [대화 비우기와 줄이기](session-context.md): 안내문 말고 대화 쪽을 가볍게 하는 법.
- 공식 플러그인 `claude-md-management`: 세션에서 알게 된 것을 CLAUDE.md에 더하자고 제안하는 명령(`/revise-claude-md`)과 CLAUDE.md를 점검하는 스킬이 들어 있다. 훅이나 바깥 연결은 없다. 지금은 기본 명령 `/doctor`, `/init`과 스스로 적는 기억이 같은 일을 한다. 또 이 플러그인의 명령 파일은 개인용 파일 이름을 `.claude.local.md`로 적는데, 공식 문서의 이름은 `CLAUDE.local.md`다. 이 차이로 실제 문제가 생기는지는 확인하지 못함. 기본 기능을 먼저 쓴다.
