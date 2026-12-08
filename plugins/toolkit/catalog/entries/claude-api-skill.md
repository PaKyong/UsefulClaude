---
id: claude-api-skill
name: /claude-api (클로드 API 참고 자료 스킬)
kind: method
categories: [ai-app]
signals: ["package:@anthropic-ai/sdk", "package:anthropic"]
verdict: recommended
evidence: official
summary: 클로드를 부르는 프로그램을 만들 때 쓰는 기본 스킬. 최신 API 사용법을 불러오고, 모델 바꾸기·프롬프트 점검·비용 줄이기·평가 세트 만들기 같은 작업 순서를 하위 명령으로 제공한다
start: `/claude-api`를 치고, 할 일이 정해져 있으면 뒤에 붙인다. 예: 새 모델로 옮길 때 `/claude-api migrate`. 코드에 `anthropic`을 쓰는 줄이 있으면 클로드가 알아서 켜기도 한다
sources:
  - https://code.claude.com/docs/en/skills.md
  - https://code.claude.com/docs/en/commands.md
  - https://www.ayautomate.com/blog/claude-code-prompt-audit
checked: 2026-12-07
---

## 무엇인가

클로드 코드에 처음부터 들어 있는 스킬(작업 안내문)이다. 깔 것이 없다.

내 프로그램이 클로드 API(클로드 모델을 코드에서 부르는 통로)를 쓸 때, 이 스킬은 클로드 API와 Managed Agents(Anthropic이 대신 돌려 주는 에이전트) 참고 자료를 프로젝트 언어에 맞게 불러온다. 코드에 `anthropic`이나 `@anthropic-ai/sdk`를 가져다 쓰는 줄이 있으면 클로드가 알아서 켠다. 직접 `/claude-api`라고 쳐도 된다.

뒤에 하위 명령을 붙이면 정해진 작업 순서가 돈다. 공식 문서에 있는 것 중 자주 쓸 만한 것:

| 하위 명령 | 하는 일 |
|---|---|
| `migrate` | 내 코드를 새 모델에 맞게 고친다 |
| `upgrade` | Anthropic SDK(코드에서 쓰는 꾸러미)의 큰 판 올림과 그에 따른 코드 수정 |
| `prompt-audit` | 프롬프트, 스킬, 도구 설명에서 옛 모델용으로 쓴 지시를 찾아 고칠 안을 보여 준다 |
| `harness-audit` | 에이전트를 돌리는 코드(반복 횟수 제한, 일꾼 나누기, 대화 길이 관리 등)에서 옛 모델용 부분을 찾는다 |
| `cost-optimize` | API 비용이 어디서 나가는지 보고, 캐시·입출력 줄이기·묶음 처리·모델 고르기 같은 절약안을 하나씩 낸다 |
| `latency-optimize` | 응답이 느린 곳을 찾아 줄이는 안을 낸다 |
| `build-eval` | 내 AI 앱을 시험할 평가 세트를 만든다 |
| `hillclimb` | 이미 있는 평가 세트를 기준으로 앱을 조금씩 고쳐 점수를 올린다 |
| `managed-agents-onboard` | Managed Agent를 새로 만드는 과정을 안내한다 |

하위 명령마다 필요한 클로드 코드 판이 다르다(예: `build-eval`과 `hillclimb`은 v2.1.259 이상, `harness-audit`은 v2.1.335 이상). 공식 문서 표에 나와 있다.

## 언제 쓰나

클로드를 부르는 앱이나 에이전트를 만들거나 고칠 때 가장 먼저 쓴다.

- 새 모델이 나와서 바꾸고 싶을 때: `/claude-api migrate`
- 프롬프트가 오래돼서 점검하고 싶을 때: `/claude-api prompt-audit`
- "고쳤더니 나아졌나?"를 재고 싶을 때: `/claude-api build-eval`로 평가 세트를 만들고 `/claude-api hillclimb`으로 고친다

## 왜 이렇게 판단했나

**추천.** 이 분야에서 기본으로 들어 있는 가장 넓은 답이다. 깔 것이 없고, 만든 곳이 API를 만든 곳과 같다.

- 공식 문서(스킬 문서, 명령 목록)에 하위 명령과 필요한 판이 모두 적혀 있다.
- 써 본 사람의 글이 하나 있다. AY Automate라는 회사가 2026-10-24에 자기들의 Claude Haiku 성능 비교용 파이썬 스크립트에 `/claude-api prompt-audit`을 돌려 봤다고 적었다(글쓴이는 Adel Dahani이지만, 글에서는 "우리"(회사)가 돌렸다고 쓴다). 2분 35초, 1.72달러가 들었고, 빈 응답 두 개를 오류로 잘못 처리하던 코드와 새 API 판에서 거부되는 설정값을 찾았다고 한다. 결과를 하나하나 직접 확인했다고 적었다. 다만 이 회사는 클로드 코드 관련 일을 파는 곳이라 무게를 조금 낮춘다.
- 공식 문서를 빼면 독립된 평이 하나뿐이라, 하위 명령 하나하나가 얼마나 잘 되는지는 확인하지 못했다.

## 조심할 점

- 하위 명령이 파일을 바로 고치는지, API를 실제로 불러 비용이 드는지는 공식 문서에 적혀 있지 않다. 문서는 `prompt-audit`과 `harness-audit`이 "고칠 안을 차이(diff)로 보여 준다"고만 한다. 위 글쓴이는 편집 도구를 끄고 돌렸다. 처음에는 따로 떼어 낸 가지(브랜치)에서 돌려 본다.
- 하위 명령마다 필요한 판이 다르다. 클로드 코드가 오래됐으면 없는 하위 명령이 있다.
- `managed-agents-secure`는 `ant` 명령줄 도구가 따로 있어야 한다.
- `/doctor prompt-audit`과 헷갈리기 쉽다. 그쪽은 클로드 코드 설정(CLAUDE.md 등)을 점검하고, 이쪽은 내가 만든 앱의 프롬프트와 코드를 점검한다(위 AY Automate 글).
- Claude Agent SDK(클로드 코드를 내 프로그램 안에 넣는 꾸러미)까지 이 스킬이 다루는지는 공식 문서에서 확인하지 못했다. 문서에는 "클로드 API와 Managed Agents"라고만 적혀 있다.

## 비슷한 것

- [AI 앱은 평가 세트부터](agent-evals-first.md): `build-eval`과 `hillclimb`이 따르는 일하는 방식.
- [agent-sdk-dev](agent-sdk-dev.md): Claude Agent SDK로 새 프로젝트를 만드는 공식 플러그인.
- [Langfuse 스킬](langfuse-skills.md), [DeepEval 스킬](deepeval-skills.md), [MLflow 스킬](mlflow-skills.md): 평가를 바깥 서비스나 도구에 남기고 싶을 때.
