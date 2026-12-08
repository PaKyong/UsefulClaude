---
id: scheduled-runs
name: 예약 실행 고르기 (/loop, 데스크톱 예약, 클라우드 예약, GitHub Actions)
kind: method
categories: [teams, automation]
verdict: recommended
evidence: official
summary: 클로드에게 같은 일을 정해진 시간마다 시키는 네 가지 기본 방법과, 컴퓨터가 켜져 있어야 하는지에 따라 고르는 기준
start: 지금 일을 잠깐 지켜볼 때는 `/loop 5m 배포가 끝났는지 보고 결과를 알려 줘`, 컴퓨터를 꺼도 돌아야 하면 `/schedule 매일 아침 9시에 어제 합쳐진 변경을 요약해 줘`처럼 친다
sources:
  - https://code.claude.com/docs/en/scheduled-tasks.md
  - https://code.claude.com/docs/en/desktop-scheduled-tasks.md
  - https://code.claude.com/docs/en/routines.md
  - https://code.claude.com/docs/en/github-actions.md
  - https://code.claude.com/docs/en/headless.md
  - https://www.humanlayer.dev/blog/brief-history-of-ralph
checked: 2026-12-04
---

## 무엇인가

"매일 아침 어제 바뀐 것을 검토해라", "5분마다 배포가 끝났는지 봐라" 같은 일을 클로드에게 맡기는 방법이다. Anthropic이 직접 제공하는 방법이 네 가지 있고, 어디서 도느냐가 다르다.

| 방법 | 어디서 도나 | 컴퓨터가 켜져 있어야 하나 | 가장 짧은 간격 | 내 컴퓨터 파일 |
|---|---|---|---|---|
| `/loop` | 열어 둔 세션 안 | 예, 세션도 열려 있어야 함 | 1분 | 쓸 수 있음 |
| 데스크톱 예약 작업 | 내 컴퓨터의 클로드 앱 | 예, 앱이 켜져 있어야 함 | 1분(화면에서 고르면 1시간) | 쓸 수 있음 |
| 클라우드 예약 작업 (`/schedule`) | Anthropic 서버 | 아니오 | 1시간 | 못 씀. GitHub에서 새로 받아 옴 |
| GitHub Actions | GitHub 서버 | 아니오 | GitHub 예약 기준 | 못 씀. 저장소만 |

쓰는 모습은 이렇다.

```
/loop 5m 배포가 끝났는지 보고 결과를 알려 줘
/schedule 매일 아침 9시에 어제 합쳐진 변경을 요약해 줘
```

- `/loop`: 간격을 빼면 클로드가 1분에서 1시간 사이로 알아서 정한다. 지시도 빼면 "하던 일 이어 하기, 변경 요청(PR) 돌보기"를 한다. `.claude/loop.md` 파일로 이 기본 지시를 바꿀 수 있다.
- 데스크톱 예약 작업: 클로드 데스크톱 앱의 예약 화면에서 만들거나 "매일 9시에 검토해 줘"라고 말로 만든다. 작업마다 권한 방식을 따로 정한다.
- 클라우드 예약 작업: 예전 이름은 루틴(routines)이다. 시간 말고도 GitHub 이벤트나 바깥에서 부르는 주소로도 시작할 수 있다.
- GitHub Actions: `/install-github-app`으로 연결하고, 작업 파일에 시간과 지시를 적는다.

## 언제 쓰나

- 지금 하는 일을 잠깐 지켜볼 때: `/loop`
- 내 컴퓨터의 파일이나 도구가 필요한 반복 일: 데스크톱 예약 작업
- 컴퓨터를 꺼도 돌아야 하는 일: 클라우드 예약 작업이나 GitHub Actions

## 왜 이렇게 판단했나

**추천.** 넷 다 Anthropic이 직접 제공하는 방법이라 플러그인을 깔 필요가 없다. 공식 문서가 앞의 셋(`/loop`, 데스크톱 예약, 클라우드 예약)을 한 표로 비교해 주고, GitHub Actions는 따로 안내한다. 다만 데스크톱 예약은 클로드 데스크톱 앱이, GitHub Actions는 GitHub 앱 연결(`/install-github-app`)이 있어야 한다. 무엇이 있는지 모르는 사람이 먼저 알아야 할 내용이다. 가벼운 `/loop`부터 써 보면 된다.

- 사람 없이 돌리는 방법을 오래 써 본 사람의 글(HumanLayer의 Dex Horthy)도 "한 번에 길게 돌리지 말고, 작은 일을 밤마다 한 번씩 예약해 돌려라"고 권한다.
- 다만 클라우드 예약 작업을 실제로 써 본 사람의 후기는 찾지 못했다. 공식 문서도 "연구용 미리보기"라고 적는다. 이 부분은 근거가 공식 문서뿐이다.

## 조심할 점

- **`/loop`는 세션을 닫으면 멈춘다.** 되풀이 작업은 만든 지 30일이 지나면 스스로 사라진다. 놓친 차례를 몰아서 돌리지도 않는다.
- **데스크톱 예약은 컴퓨터가 잠들면 건너뛴다.** 깨어나면 놓친 것 중 가장 최근 한 번만 돌린다. 아침 9시 작업이 밤 11시에 돌 수 있다.
- **클라우드 예약은 내 GitHub 계정으로 움직인다.** 커밋과 변경 요청이 내 이름으로 올라간다. 따로 시키지 않으면 `claude/`로 시작하는 브랜치에 올린다. 구독 사용량을 쓰고, claude.ai 구독이 있어야 한다.
- **권한 확인 창에서 멈춘다.** 사람 없이 도는 작업이 허락을 기다리며 서 있을 수 있다. 처음에 한 번 직접 돌려 보고 필요한 허락을 정해 둔다.
- **GitHub Actions는 돈이 두 군데서 나간다.** GitHub 실행 시간과 클로드 사용량이다.
- 정해진 시각보다 몇 분에서 30분까지 늦게 돌 수 있다. 일부러 그렇게 흩어 놓는다.

## 비슷한 것

- [/goal](goal-command.md): 시간마다가 아니라 "조건이 채워질 때까지" 이어서 일하게 한다.
- 컴퓨터의 예약 기능(cron)에 `claude -p "지시"`를 직접 걸 수도 있다. 화면 없이 한 번 돌고 끝나는 방식이다. 자유롭지만 권한과 비용 한도를 스스로 정해야 한다(`--permission-mode`, `--max-budget-usd`).
- 목록의 [ralph-loop](ralph-loop.md) 플러그인은 예약이 아니라 한 세션 안의 반복이다.
