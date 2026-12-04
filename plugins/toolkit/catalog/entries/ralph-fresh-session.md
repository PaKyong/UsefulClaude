---
id: ralph-fresh-session
name: 랄프 방식 (작은 작업마다 새 세션으로 되풀이)
kind: method
categories: [teams]
verdict: watch
evidence: multiple
tried: 조사만 함
summary: 계획 파일에서 작업 하나만 골라 끝내고 종료하는 클로드를 스크립트로 계속 새로 띄워서, 대화가 쌓이지 않게 긴 일을 맡기는 방법
sources:
  - https://ghuntley.com/ralph/
  - https://www.humanlayer.dev/blog/brief-history-of-ralph
  - https://www.aihero.dev/why-the-anthropic-ralph-plugin-sucks
  - https://www.geocod.io/code-and-coordinates/2026-01-27-ralph-loops
  - https://codecentric.de/en/knowledge-hub/blog/the-ralph-wiggum-loop-autonomous-code-generation-with-a-fresh-context
  - https://code.claude.com/docs/en/headless.md
checked: 2026-12-04
---

## 무엇인가

Geoffrey Huntley가 2025년 7월에 알린 방법이다. 목록의 [ralph-loop](ralph-loop.md) 플러그인이 흉내 낸 원래 방식이고, 플러그인과는 동작이 다르다.

원리는 세 가지다.

1. **할 일과 진행 상황을 파일에 둔다.** 무엇을 만들지 적은 문서, 작업 목록, 지금까지 한 일을 적는 파일.
2. **클로드를 띄워서 작업 하나만 시킨다.** 클로드는 파일을 읽고, 안 끝난 작업 하나를 골라 끝내고, 테스트하고, 커밋하고, 목록에 표시한 뒤 종료한다.
3. **스크립트가 클로드를 다시 띄운다.** 새로 뜬 클로드는 앞의 대화를 모른다. 파일과 git 기록만 보고 다음 작업을 고른다.

핵심은 3번이다. 대화가 길어지면 클로드가 흐려지는데, 작업마다 새로 시작하면 늘 맑은 상태에서 일한다. 이 방법의 역사를 정리한 Dex Horthy는 "오래 돌리는 것이 요점이 아니라, 일을 작게 잘라 각각 따로 맡기는 것이 요점"이라고 했다.

요즘 클로드로는 화면 없이 한 번 돌고 끝나는 `claude -p`를 반복문에 넣는 꼴이 된다. 아래는 공식 문서에 있는 옵션으로 짠 예시이고, 직접 돌려 본 것은 아니다.

```bash
for i in $(seq 1 10); do
  claude -p "PLAN.md에서 안 끝난 작업 하나만 골라 끝내라. 테스트를 돌리고, 커밋하고, PLAN.md에 표시해라." \
    --permission-mode auto --permission-prompts none
done
```

## 언제 쓰나

새로 만드는 작은 프로젝트에서, 요구 사항을 꼼꼼히 적어 둘 수 있고, 테스트로 됐는지 확인할 수 있을 때. 써 본 사람들의 예는 주말 동안 앱 두 개 만들기(Geocodio의 Mathias Hansen), 16단계 계획을 4시간에 걸쳐 돌리기(codecentric의 Johannes Barop)다.

## 왜 이렇게 판단했나

**지켜보기.** 여러 곳이 효과가 있다고 하지만, 위험과 비용이 크고 기본 기능으로 먼저 해 볼 길이 있다.

좋게 본 근거:

- 만든 사람 말고 네 곳의 글을 읽었고, 그중 셋은 직접 돌려 본 경험을 적었다(HumanLayer, Geocodio, codecentric). 플러그인보다 이 원래 방식이 낫다는 데 의견이 모인다(AI Hero, HumanLayer).

조심스럽게 본 근거:

- **권한 확인을 건너뛰어야 돌아간다.** 사람이 없으니 허락을 눌러 줄 수 없다. codecentric 글은 그래서 격리된 환경(샌드박스)이 꼭 있어야 한다고 한다.
- **사용량이 빨리 준다.** Geocodio 글은 "사용 한도를 박살 낸다"고 했고, 동료가 월 200달러 구독 두 개를 며칠 만에 다 썼다고 적었다. codecentric은 작은 앱 하나에 약 70유로가 들었다.
- **이미 있는 코드에는 권하지 않는다.** 만든 사람 스스로 기존 코드에는 절대 안 쓴다고 했다. 코드가 사람이 읽는 속도보다 빨리 쌓인다.
- **명세가 약하면 결과도 약하다.** Dex Horthy는 큰 고치기를 맡겼다가 충돌이 나서 끝내 합치지 못했다고 적었다.
- 기본 기능인 [/goal](goal-command.md)이 "끝날 때까지 계속"을 맡고, 서브에이전트와 [동적 워크플로](dynamic-workflows.md)가 "작업마다 새 대화"를 맡는다. 권한을 다 풀지 않고도 비슷한 효과를 볼 수 있다.

만든 사람의 글에 실린 성과(큰 계약 일을 297달러어치 사용량으로 끝냈다)는 다른 사람이 보낸 메시지를 캡처해 올린 것이고 따로 확인하지 못했다.

## 조심할 점

- 반복 횟수를 꼭 정한다. 처음에는 10번 안쪽으로 한다(Geocodio의 권고).
- 따로 만든 브랜치나 버려도 되는 폴더에서 돌린다.
- 한 번에 크게 맡기지 않는다. 작은 변경을 밤마다 한 번씩 돌리고 아침에 합치는 식이 낫다는 권고가 있다(HumanLayer).
- 위 예시의 `--permission-mode auto`는 AI가 동작마다 위험한지 판단하는 방식이다. 원래 글들이 쓰는 "전부 허락"보다 안전하지만, 막히는 동작이 생길 수 있다. `--permission-prompts none`은 클로드 코드 2.1.259 판부터 있다. 이 조합으로 돌려 본 후기는 찾지 못했다.

## 비슷한 것

- [/goal](goal-command.md): 한 세션 안에서 조건이 채워질 때까지 계속한다. 대화가 쌓인다는 점이 다르다. 먼저 써 볼 것.
- [ralph-loop](ralph-loop.md) 플러그인: 이름만 같고 한 세션 안에서 돈다. 비추천.
- 목록의 [superpowers](superpowers.md): 계획의 작업마다 일꾼을 새로 띄워 맡기는 스킬이 있다. 사람이 지켜보는 상태에서 같은 원리를 쓴다.
- [예약 실행 고르기](scheduled-runs.md): 밤마다 한 번씩 돌리는 쪽.
