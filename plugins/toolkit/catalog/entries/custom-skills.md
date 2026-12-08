---
id: custom-skills
name: 내 스킬 만들기 (되풀이하는 지시를 SKILL.md로 저장하기)
kind: method
categories: [claude-config]
verdict: try
evidence: multiple
summary: 채팅에 매번 붙여 넣던 절차나 지시를 파일 하나(SKILL.md)로 저장해 두고 /이름으로 부르거나 클로드가 알아서 꺼내 쓰게 하는 기본 기능. 스킬을 만들고 시험해 주는 공식 플러그인 skill-creator도 함께 다룬다
start: 같은 절차를 또 붙여 넣고 있다면, 그 절차를 `.claude/skills/이름/SKILL.md`에 적고 `/이름`으로 불러 본다
sources:
  - https://code.claude.com/docs/en/skills.md
  - https://code.claude.com/docs/en/features-overview.md
  - https://code.claude.com/docs/en/best-practices.md
  - https://code.claude.com/docs/en/commands.md
  - https://code.claude.com/docs/en/changelog
  - https://claude.com/blog/improving-skill-creator-test-measure-and-refine-agent-skills
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator
  - https://scottspence.com/posts/measuring-claude-code-skill-activation-with-sandboxed-evals
  - https://scottspence.com/posts/claude-code-skills-dont-auto-activate
  - https://tessl.io/blog/anthropic-brings-evals-to-skill-creator-heres-why-thats-a-big-deal
checked: 2026-12-07
---

## 무엇인가

스킬은 클로드에게 주는 작업 안내문이다. 폴더 하나에 `SKILL.md` 파일을 넣으면 된다. 기본 기능이라 깔 것이 없다.

- 모든 프로젝트에서 쓰려면: `~/.claude/skills/이름/SKILL.md` (클라우드 세션에서는 안 읽힌다)
- 프로젝트 하나에만: 그 프로젝트의 `.claude/skills/이름/SKILL.md` (git에 올리면 같이 일하는 사람도 쓴다)

예전의 사용자 명령(`.claude/commands/`)은 스킬로 합쳐졌다. 옛 파일도 그대로 동작한다.

공식 문서의 본보기다. 배포 절차를 저장해 두고 `/release`로 부른다.

```markdown
---
name: release
description: Cut a new release. Bumps the version, writes the changelog entry, tags it and pushes the tag so CI can publish.
disable-model-invocation: true
---
1. Make sure you're on main with a clean tree. If not, stop and ask.
2. Run `pnpm changeset version` and commit the result.
3. Summarize the PRs merged since the last tag into CHANGELOG.md, one line each.
4. Tag `v<new version>` and push the tag.
```

맨 위에 적는 것 중 알아 둘 것:

- `description`: 클로드가 "지금 이 스킬을 꺼낼까"를 고를 때 읽는 글이다. 무엇을 하는지와 언제 쓰는지를 적고, 가장 중요한 쓰임새를 앞에 둔다.
- `disable-model-invocation: true`: 클로드가 스스로는 못 꺼내고, 내가 `/이름`을 쳐야만 돈다. 배포나 푸시처럼 밖에 영향을 주는 절차에 붙인다. 이렇게 해 두면 설명 글도 실리지 않아서 평소에 자리를 차지하지 않는다.
- `allowed-tools`: 이 스킬이 도는 동안 묻지 않고 쓸 도구.
- `background: false`: 스킬을 뒤로 돌리지 않고 대화 안에서 끝까지 돌게 한다. `context: fork`(따로 띄운 일꾼에서 돌리기)를 붙인 스킬은 원래 뒤에서 돌고, 2.1.337 판부터는 데스크톱 앱, 클라우드, Remote Control 세션에서(다른 회사 클라우드로 쓸 때는 빼고) 도는 스킬을 "Run in background"로 뒤로 넘길 수도 있다. 결과를 기다렸다가 이어서 써야 하는 스킬이나, 뒤에서 도는 일꾼에게서 빠지는 도구(예: 사용자에게 묻는 도구)가 필요한 스킬에 붙인다. 공식 문서는 아직 `context: fork`인 경우만 설명하고, 뒤로 넘기기와의 관계는 변경 기록에만 있다.

스킬이 [CLAUDE.md](claude-md-writing.md)보다 가벼운 까닭은 실리는 때가 다르기 때문이다. 세션마다 이름과 설명만 실리고, 본문은 실제로 쓸 때만 실린다.

지금 어떤 스킬이 있는지는 `/skills`, 스킬마다 드는 자리와 쓰인 횟수는 `/skill-doctor`로 본다.

### 공식 플러그인 skill-creator

스킬을 같이 써 주고 시험까지 돌려 주는 Anthropic의 플러그인이다. 공식 문서와 발표 글에 따르면 하는 일은 이렇다.

- 시험용 요청과 기대하는 결과를 스킬 폴더의 `evals/evals.json`에 적는다.
- 시험마다 일꾼을 따로 띄워서, 스킬이 있을 때와 없을 때의 결과를 비교한다(통과율, 걸린 시간, 토큰).
- 스킬의 두 판을 어느 쪽인지 가린 채로 비교한다.
- 설명 글(`description`)을 고쳐서 엉뚱한 요청에 불리거나 불려야 할 때 안 불리는 것을 줄인다.

까는 명령은 `/plugin install skill-creator@claude-plugins-official`. 저장소를 보면 스킬 하나와 그 스킬이 쓰는 파이썬 스크립트가 들어 있다. 훅(자동 실행 규칙)과 MCP 서버 설정은 없다. 시험을 돌릴 때 스크립트가 `claude -p`(화면 없이 한 번 실행)를 여러 번 부르므로 그만큼 사용량이 더 든다.

## 언제 쓰나

공식 문서의 기준: 일을 시작할 때마다 같은 요청문을 치고 있을 때, 같은 절차를 채팅에 세 번째 붙여 넣고 있을 때. 미리 만들어 두는 것이 아니라 되풀이가 보일 때 만든다.

예: 팀의 배포 순서, 장애가 났을 때 확인하는 순서, API 문서를 쓰는 규칙.

## 왜 이렇게 판단했나

**써 볼 만함.** 반은 지금 써도 되고 반은 근거가 약하다. 내가 `/이름`으로 부르는 절차 스킬부터 만들어 본다.

지금 써도 되는 쪽: **내가 `/이름`으로 부르는 절차 스킬.** 부르면 확실히 실리고, 공식 문서가 팀 절차를 두는 자리로 권한다.

근거가 약한 쪽: **클로드가 알아서 꺼내 쓰기를 기대하는 스킬.**

- Scott Spence는 자기가 만든 조사용 스킬을 클로드가 번번이 건너뛰는 것을 겪고(2025년 11월 글), 직접 재 봤다(2026년 2월 글). Sonnet 4.5로 요청 22개를 두 번 돌렸더니, 아무 장치가 없을 때 스킬이 꺼내진 비율이 55%와 50%였다. 요청을 보낼 때마다 스킬을 쓸지 먼저 따져 보게 강제하는 훅(그가 forced-eval이라고 부르는 것)을 걸자 두 번 다 100%가 됐다. 더 까다로운 요청 24개에서는 그 훅을 걸고도 75%였다. 파는 것이 없는 개인 블로그다. 다만 시험한 모델이 지금의 기본 모델보다 여러 세대 앞이다. 지금 모델에서도 그런지는 확인하지 못함.
- Anthropic의 발표 글(2026년 3월)도 자기들의 공개 스킬 6개 중 5개가 설명 글을 고친 뒤 더 잘 불렸다고 적었다. 처음 쓴 설명 글로는 잘 안 불리는 일이 흔하다는 뜻으로 읽었다. 어떻게 쟀는지는 글에 없다.

skill-creator의 시험 기능도 아직 근거가 약하다.

- 직접 돌려 본 글이 하나 있다(Tessl의 Baptiste Fernandez, 2026년 3월). 간단한 코드 검토 스킬을 만들어 시험했더니 스킬이 있을 때와 없을 때가 모두 100점이 나와서 차이를 보여 주지 못했다. 시험 문제가 요즘 모델에게 너무 쉬웠기 때문이라고 그는 풀이했다. Tessl은 경쟁 서비스를 파는 회사라 무게를 낮춰 봤다.
- 그 밖에 직접 써 본 사람의 글은 영어로도 한국어로도 찾지 못했다.

## 조심할 점

- **스킬도 부탁이지 강제가 아니다.** 공식 문서는 반드시 지켜야 하는 규칙은 스킬이 아니라 훅으로 옮기라고 한다.
- **한 번 실린 스킬은 다시 읽지 않는다.** 대화가 요약되면 스킬마다 앞부분(5,000토큰)만 남고, 여러 스킬을 합쳐 25,000토큰까지만 남는다. 중요한 지시를 파일 위쪽에 쓴다. 클로드가 스킬을 안 따르기 시작하면 다시 부른다.
- **설명 글에는 한도가 둘 있다.** 스킬 하나의 설명(`description`과 `when_to_use`를 합친 것)은 1,536자까지다. 모든 스킬의 설명을 모은 목록은 모델이 한 번에 담는 양의 1%까지라서, 스킬이 아주 많으면 덜 쓰는 스킬의 설명부터 빠진다. 그러면 클로드가 그 스킬을 알아서 꺼내지 못한다.
- **`SKILL.md`는 500줄 아래로.** 긴 참고 자료는 같은 폴더의 다른 파일로 빼고 본문에서 가리킨다.
- **남의 스킬은 읽어 보고 넣는다.** 스킬 본문에는 실릴 때 셸 명령을 실행하게 하는 문법이 있고, `allowed-tools`는 묻지 않고 쓸 도구를 넓힌다. [깔기 전에 살펴보기](plugin-vetting.md) 참고.
- 공식 문서는 CLAUDE.md와 같은 원칙을 스킬에도 적용한다. 클로드가 스스로 알아낼 수 없는 것만 적는다.

## 비슷한 것

- 목록의 [CLAUDE.md 짧게 쓰기](claude-md-writing.md): 매 세션 알아야 하는 사실은 그쪽, 가끔 쓰는 절차는 스킬.
- 목록의 [역할별 서브에이전트](role-subagents.md): 역할 파일의 `skills` 항목으로 일꾼에게 스킬을 미리 실어 준다.
- 목록의 [mattpocock/skills](mattpocock-skills.md), [superpowers](superpowers.md): 남이 만들어 둔 스킬 묶음. 내 절차를 직접 적는 것과는 쓰임이 다르다.
- 기본 명령 `claude plugin eval`: 플러그인에 담긴 스킬을 시험하는 공식 명령. skill-creator의 시험 파일과는 형식이 서로 다르다.
