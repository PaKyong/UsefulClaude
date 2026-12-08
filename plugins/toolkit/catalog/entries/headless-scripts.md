---
id: headless-scripts
name: 화면 없이 돌리기 (claude -p를 스크립트에 넣기)
kind: method
categories: [automation]
verdict: recommended
evidence: official
summary: 대화창을 띄우지 않고 `claude -p "지시"` 한 줄로 클로드를 한 번 돌리고 끝내는 기본 기능. 셸 스크립트, 예약 작업(cron), npm 스크립트, git 훅 안에 넣어 반복 일을 맡길 때 쓴다
start: 터미널에서 `claude -p "이 프로젝트를 요약해"`처럼 지시를 한 줄로 쳐 본다. 잘 되면 그 줄을 셸 스크립트나 예약 작업(cron)에 넣는다
sources:
  - https://code.claude.com/docs/en/headless.md
  - https://code.claude.com/docs/en/authentication.md
  - https://code.claude.com/docs/en/mcp.md
  - https://wmedia.es/en/tips/claude-code-dangerously-skip-permissions-silent-failure
  - https://dev.to/unfairhq/how-to-move-claude-code-sessions-from-local-terminal-tests-to-reliable-scheduled-cron-jobs-3ee6
  - https://dev.to/stacknotice/claude-code-in-scripts-headless-mode-and-automation-2026-1mig
checked: 2026-12-07
---

## 무엇인가

클로드를 "명령줄 프로그램 하나"처럼 쓰는 기본 기능이다. 깔 것이 없다. `-p`(또는 `--print`)를 붙이면 대화창 없이 지시 한 번을 처리하고, 답을 화면(표준 출력)에 찍고 끝난다.

```bash
# 로그를 넘겨주고 원인 설명을 파일로 받기
cat build-error.txt | claude -p '이 빌드 오류의 원인을 짧게 설명해' > output.txt

# 결과를 JSON으로 받아 필요한 칸만 꺼내기
claude -p "이 프로젝트를 요약해" --output-format json | jq -r '.result'
```

알아 둘 것:

- **입력과 출력**: 다른 명령의 결과를 파이프(`|`)로 넘길 수 있다. 넘기는 양은 10MB까지다. 출력 형식은 셋이다. 그냥 글(`text`, 기본), 결과와 비용·세션 번호가 든 JSON(`json`), 진행 상황을 한 줄씩 흘려 주는 JSON(`stream-json`).
- **정해진 모양으로 받기**: `--json-schema`에 원하는 모양을 적으면 결과가 `structured_output` 칸에 그 모양으로 담긴다. 클로드가 거절하는 등으로 실패하면 이 칸이 아예 없으니 스크립트에서 먼저 확인한다.
- **성공·실패 신호**: 잘 끝나면 종료 코드 0, 실패하면 0이 아닌 값을 낸다. 스크립트에서 이것으로 갈라 칠 수 있다(아래 "조심할 점"에 함정이 있다).
- **이어서 하기**: `--continue`는 가장 최근 대화를, `--resume <세션 번호>`는 특정 대화를 이어 간다. 세션 번호는 JSON 출력의 `session_id`에 있다.
- **허락 미리 정하기**: 화면이 없으니 "이거 해도 돼요?"에 답할 사람이 없다. `--allowedTools "Read,Edit,Bash(git diff *)"`처럼 쓸 도구를 미리 허락하거나, `--permission-mode`로 기본 방식을 정한다. 문서에 따르면 v2.1.302부터는 아무것도 안 정하면 "수동 허락" 방식으로 시작하고, 허락이 필요한 일은 따로 정하지 않아도 거절된다. `--permission-prompts none`(v2.1.259 이상)은 "물어볼 일은 모두 거절하고 계속 가라"는 옵션인데, 주로 허락 질문에 대신 답하는 프로그램(Agent SDK 앱이나 `--permission-prompt-tool`로 넘긴 도구)을 붙였을 때 의미가 있다. 이것을 안 붙이면 그 프로그램의 답을 기다린다.
- **만들어 둔 스킬 부르기**: 지시를 `/스킬이름`으로 시작하면 직접 만든 스킬과 명령도 돈다. `/login`처럼 대화창에서만 되는 기본 명령은 안 된다.
- **빨리 띄우기(`--bare`)**: 훅, 스킬, MCP 도구, CLAUDE.md, 자동 기억을 읽지 않고 바로 시작한다. 문서는 스크립트에서는 이것을 권하고, 앞으로 `-p`의 기본값이 될 것이라고 적는다. 대신 구독 로그인을 쓰지 않으므로 `ANTHROPIC_API_KEY`(API 요금)를 넣거나, `--settings`에 키를 꺼내 주는 명령(`apiKeyHelper`)을 적어야 한다.

**로그인.** 예약 작업이나 서버처럼 브라우저를 못 여는 곳에서는 `claude setup-token`으로 1년짜리 토큰을 만들어 `CLAUDE_CODE_OAUTH_TOKEN` 환경 변수에 넣는다. 이 토큰은 구독(Pro, Max, Ultra, Team, Enterprise)으로 돈다. 다만 `--bare`에서는 이 토큰을 읽지 않는다.

## 언제 쓰나

"사람이 매번 같은 말을 쳐 넣는" 일이면 이것부터 본다.

- `package.json`에 `"lint:claude": "git diff main | claude -p \"오타만 찾아 파일:줄로 적어\""`처럼 넣어 두고 `npm run lint:claude`로 부르기 (공식 문서의 예)
- 예약 작업(cron)으로 매일 아침 서버 로그를 요약해 파일로 남기기
- 변경 요청(PR) 번호를 받아 `gh pr diff "$1" | claude -p ...`로 검토 결과를 JSON으로 뽑는 스크립트 만들기

## 왜 이렇게 판단했나

**추천.** 클로드를 다른 프로그램과 잇는 가장 기본 수단이고, 공식 문서가 옵션 하나하나와 예시를 자세히 적는다. 이미 목록에 있는 [예약 실행 고르기](scheduled-runs.md)의 GitHub Actions, [랄프 방식](ralph-fresh-session.md)도 결국 이 기능 위에서 돈다.

- 여러 글이 같은 쓰임새(파이프로 넘기기, JSON으로 받아 `jq`로 꺼내기, 예약 작업에 걸기)를 설명한다. 다만 블로그 글 대부분은 사용법 정리이고 직접 오래 써 본 기록은 드물다(stacknotice 글, unfairhq 글 모두 직접 돌려 본 결과는 보이지 않는다).
- 직접 시험해 본 글이 하나 있다. Wmedia는 v2.1.220에서 "허락이 거절돼 파일을 하나도 못 만들었는데도 종료 코드 0, `success`로 끝난다"는 것을 확인하고, 결과 JSON의 `permission_denials`(거절된 요청 목록)를 따로 검사하라고 권한다. 이 함정만 알면 쓸 만하다고 판단했다.

## 조심할 점

- **"성공"이 진짜 성공이 아닐 수 있다.** 위 시험 결과처럼 허락이 거절돼 아무 일도 안 했는데 종료 코드가 0일 수 있다. `--output-format json`으로 받고 `permission_denials`가 비어 있는지, 결과 파일이 실제로 생겼는지 확인한다.
- **아무 폴더에서나 돌리지 않는다.** `--bare` 없이 돌리면 그 폴더의 `.claude/settings.json`에 적힌 훅과 `.mcp.json`의 MCP 도구가 "이 폴더를 믿겠습니까?" 확인 없이 바로 돈다. 남이 만든 저장소에서 돌릴 때는 `--bare`를 쓴다.
- **예약 작업(cron)은 환경이 다르다.** unfairhq 글은 cron이 최소한의 환경으로 돌아서 평소 셸의 PATH(명령을 찾는 경로)와 셸 설정의 환경 변수가 빠진다고 적는다. 그래서 클로드가 `git`이나 `node` 같은 명령을 못 찾거나 로그인에 실패할 수 있다고 한다. 스크립트 맨 앞에서 PATH와 필요한 환경 변수를 정한다.
- **API 키가 있으면 그것이 먼저 쓰인다.** `-p`에서는 `ANTHROPIC_API_KEY`가 있으면 묻지 않고 그 키(API 요금)를 쓴다. 구독으로 돌릴 생각이었다면 이 변수를 지운다.
- **비용 한도를 건다.** `--max-budget-usd`로 한 번 실행의 상한을 정할 수 있다. JSON 출력의 `total_cost_usd`는 내 컴퓨터가 계산한 추정치라 실제 청구와 다를 수 있다.
- `--dangerously-skip-permissions`로 허락을 모두 건너뛰는 예시가 블로그에 흔하다. Wmedia 글도 격리된 컨테이너나 가상 머신 밖에서는 쓰지 말라고 한다.
- 매번 새로 시작하므로 앞의 실행에서 정한 것을 기억하지 못한다. 이어 가야 하면 `--resume`이나 결정 사항을 적은 파일을 쓴다.

## 비슷한 것

- [예약 실행 고르기](scheduled-runs.md): 정해진 시간마다 돌리는 것이 목적이면 데스크톱·클라우드 예약 작업이 cron보다 설정이 적다.
- [랄프 방식](ralph-fresh-session.md): `claude -p`를 반복문 안에서 계속 새로 띄우는 방법.
- 더 세밀하게 다루려면 같은 기능을 파이썬·타입스크립트 꾸러미로 쓰는 Agent SDK가 있다(이 분야 밖, AI 앱 쪽).
- [내 스킬 만들기](custom-skills.md): 반복 절차를 스킬로 만들어 두면 `claude -p "/스킬이름"`으로 그대로 부를 수 있다.
