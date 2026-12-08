---
id: review-commands
name: /code-review와 /simplify (기본 검토·정리 명령)
kind: method
categories: [quality]
verdict: recommended
evidence: official
summary: 방금 고친 코드를 다시 읽혀서 버그를 찾거나(/code-review) 군더더기를 정리하게(/simplify) 하는 기본 명령 두 개. 버그 찾기는 그 대화를 본 적 없는 새 일꾼이 맡는다
start: 커밋하기 전에 `/code-review`를 쳐서 버그를 찾고, 이어서 `/simplify`로 바뀐 코드를 정리한 뒤 테스트를 다시 돌린다
sources:
  - https://code.claude.com/docs/en/code-review-local.md
  - https://code.claude.com/docs/en/commands.md
  - https://code.claude.com/docs/en/ultrareview.md
  - https://code.claude.com/docs/en/best-practices.md
  - https://code.claude.com/docs/en/changelog
  - https://claude.com/blog/building-verification-loops-in-claude-code-with-skills
  - https://news.ycombinator.com/item?id=48295884
  - https://bestagent.dev/claude-code-review-bugs-only-tested-2026
  - https://dev.to/frr149/from-simplify-to-the-jedi-council-how-i-built-a-code-review-with-kent-beck-martin-fowler-and-16d9
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/pr-review-toolkit
checked: 2026-12-07
---

## 무엇인가

클로드 기본 명령이라 깔 것이 없다. 둘 다 "방금 고친 코드를 다시 읽어 보는" 명령인데 보는 것이 다르다.

- **`/code-review`** (줄여서 `/review`): 버그 찾기. 지금 브랜치에서 바뀐 내용을 읽고 잘못 동작할 곳을 찾아 알려 준다. 터미널에서는 따로 띄운 일꾼(서브에이전트)이 뒤에서 검토하므로, 그동안 하던 일을 계속할 수 있다.
- **`/simplify`**: 정리하기. 일꾼 넷이 동시에 "이미 있는 함수를 또 만들지 않았나, 더 단순하게 쓸 수 있나, 느린 곳은 없나, 맞는 자리에 만들었나"를 보고 바로 고친다. 버그는 찾지 않는다.

자주 쓰는 모양은 이렇다.

```
/code-review                지금 브랜치의 변경과 아직 커밋하지 않은 변경
/code-review 1234           변경 요청(PR) 1234번
/code-review src/auth       폴더 하나
/code-review high --fix     더 넓게 보고, 찾은 것을 바로 고친다
/code-review --comment      찾은 것을 PR에 댓글로 단다
/simplify                   바뀐 코드를 정리한다
```

앞에 붙이는 `low`부터 `max`까지는 얼마나 넓게 볼지다. `low`는 확신이 큰 것만 알려 줘서 헛지적이 적고, `medium`에서 `max`로 갈수록 더 많이 찾는다. 한 번 적은 단계는 다음에도 그대로 쓴다.

`/code-review ultra`는 따로 봐야 한다. 내 컴퓨터가 아니라 Anthropic 서버에서 일꾼 여럿이 깊게 검토하고, 찾은 것을 하나씩 다시 확인한 뒤 알려 준다. 5분에서 15분쯤 걸리고 돈이 따로 든다. 아직 미리보기 단계다.

## 언제 쓰나

커밋하거나 PR을 올리기 전에 쓴다. 예: 기능을 다 만든 뒤 `/code-review`로 버그를 보고, `/simplify`로 정리하고, 테스트를 다시 돌린다. Claude Code를 만드는 팀도 이 둘에 실제로 돌려 보는 명령(`/verify`)을 이어 붙여 쓴다고 팀원이 쓴 글에 나온다.

남이 올린 PR을 승인하기 전에 `/code-review 1234`로 먼저 훑어보는 데도 쓴다.

## 왜 이렇게 판단했나

**추천.** 깔 것이 없고, 공식 문서가 권하는 검토 방법이고, 써 본 사람들의 글도 쓸 만하다는 쪽이 많다. 다만 지적이 다 맞지는 않는다.

- 공식 문서는 "코드를 쓰지 않은 쪽에게 검토를 맡기라"고 한다. 검토하는 일꾼은 그 코드를 만든 대화를 본 적이 없어서, 코드를 쓸 때의 생각에 끌려가지 않는다.
- 목록에서 이미 비추천한 [code-review 플러그인](code-review.md), [code-simplifier](code-simplifier.md)가 하던 일을 기본 기능이 한다.
- 해커뉴스(개발자 토론 사이트)에서는 자주 쓴다는 사람이 "고민하지 말고 `/code-review xhigh --fix`를 쓰라"고 했다. 같은 토론에 "그냥 '검토해 줘'라고 하는 편이 단순하고 훨씬 싸다"는 반대 의견도 있다.
- 직접 시험했다는 글이 하나 있다(bestagent.dev). 버그 12개를 일부러 심은 222줄짜리 파이썬 변경을 돌렸더니 `medium`, `high`, `xhigh`에서 2.1.330 판은 일곱 번 모두 12개를 다 찾았고, 2.1.327 판은 일곱 번 중 여섯 번 다 찾았다. 모델 하나(Opus 5.5)로만 시험했고 `max`와 `ultra`는 시험하지 않았다. 그런데 버그를 다 고친 코드에도 `medium`에서 4개에서 6개를 지적했고, 그런 코드에 "중요" 표시를 붙인 지적 26개 중 실제 문제는 10개였다. 이 사이트는 제휴 링크가 있고 글쓴이 이름이 없어서 무게를 낮춰 봤다.
- `/simplify`를 500줄쯤 되는 변경에 돌려 본 개발자 글(Fernando Rodriguez)은 지적 8개 중 3개는 쓸모 있었고 3개에서 4개는 헛지적이었다고 한다. 이유로 "프로젝트 사정을 모른 채 변경만 보기 때문"을 들었다. 다만 이것은 옛 `/simplify` 이야기다. 글(4월 30일자)은 일꾼 셋(다시 쓸 수 있는 코드, 품질, 효율)이 도는 명령을 설명하는데, 지금 `/simplify`는 일꾼이 넷이다. 문서에 따르면 2.1.147 판 전에는 지금의 `/code-review` 자리에 있던 명령의 이름이 `/simplify`였다.
- `ultra`는 추천에 넣지 않는다. 문서는 찾은 것을 하나씩 다시 확인해서 알려 준다고 하지만, 같은 해커뉴스 토론에 세 번 돌려 봤는데 기대에 못 미쳤다는 후기가 있다.

독립적으로 숫자를 잰 자료는 위의 bestagent.dev 하나뿐이다.

## 조심할 점

- **지적을 전부 고치지 않는다.** 공식 문서가 직접 경고한다. 검토자는 문제를 찾으라고 하면 뭐든 찾아내고, 그것을 다 고치면 필요 없는 구조와 일어날 수 없는 경우의 테스트만 늘어난다.
- **`--fix`와 `/simplify`는 파일을 고친다.** 먼저 커밋해 두고, 끝나면 테스트를 다시 돌린다. 뒤에서 돈 검토가 `--fix`로 고친 파일은 되돌리기 명령(`/rewind`)으로 돌아오지 않아서 git으로 되돌려야 한다.
- **사용량이 든다.** 보통 검토는 그 세션의 사용량으로 잡힌다. `ultra`는 Pro, Max, Ultra 요금제에 무료 3번이 있고(다시 채워지지 않는다), 그 뒤로는 한 번에 보통 5달러에서 25달러가 따로 나간다. 해커뉴스에서 Claude Code 팀의 Boris Cherny는 3달러에서 20달러라고 적었는데, 공식 문서의 숫자를 따랐다.
- **프로젝트 규칙은 `CLAUDE.md`에 적는다.** 검토가 그것을 따른다. 검토 전용 규칙 파일(`REVIEW.md`)도 이제 따르는 것으로 보인다. 변경 기록에 따르면 2026년 11월 30일(2.1.333)에 저장소 맨 위의 `REVIEW.md`를, 12월 1일(2.1.334)에 폴더마다 둔 `REVIEW.md`를 따르게 됐고, 그 뒤 판들에 관련 오류 수정이 이어졌다. 2.1.337 판에서도 `REVIEW.md`가 150,000바이트를 넘거나, 폴더 이름에 괄호가 있거나, 저장소가 클 때 규칙 일부를 건너뛰던 것을 고쳤다. 검토 안내 문서에는 12월 7일에 다시 봐도 "읽지 않는다"고 적혀 있어 두 출처가 엇갈리는데, 변경 기록이 여러 판에 걸쳐 다루고 있어 문서 쪽이 옛 내용이라고 봤다.
- "검토해 줘"라고 말하면 클로드가 이 명령을 스스로 부를 수 있다. `ultra`는 사람이 직접 칠 때만 돈다.

## 비슷한 것

- [code-review 플러그인](code-review.md), [code-simplifier](code-simplifier.md): 같은 일을 하는 옛 플러그인. 비추천.
- [superpowers](superpowers.md)의 검토 스킬: 작업 하나를 마칠 때마다 새 일꾼에게 검토를 맡긴다.
- [검사 수단 주기](check-loop.md): 검토는 "읽어서" 찾고, 테스트와 훅은 "돌려서" 찾는다. 같이 쓴다.
- 기본 명령 [/security-review](security-review-command.md): 보안 문제만 본다.
- 공식 플러그인 목록의 pr-review-toolkit도 검토용 일꾼 여섯을 준다. 기본 명령과 겹쳐서 설명 파일은 따로 쓰지 않았다.
