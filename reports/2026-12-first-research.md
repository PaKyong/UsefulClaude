# 첫 조사 기록 (2026년 12월)

목록을 처음 채우면서 한 조사의 기록이다. 분야마다 무엇을 썼고, 무엇을 살펴보고 뺐고, 무엇을 확인하지 못했는지 적는다. 설명 파일 자체는 `plugins/toolkit/catalog/entries/`에, 분야별 표는 [plugins/toolkit/catalog/README.md](../plugins/toolkit/catalog/README.md)에 있다.

조사 방법은 [RESEARCH.md](../plugins/toolkit/catalog/RESEARCH.md)에 있다. 분야마다 에이전트 하나가 조사해서 쓰고, 다른 에이전트가 출처를 다시 열어 확인했다. 조사한 것은 모두 "조사만 함"이다. 써 본 것이 아니다.

## 요약 (2026-12-07)

14개 분야를 모두 한 번씩 조사했다. 설명 파일은 100개이고 추천 34, 지켜보기 61, 비추천 5다. 비어 있는 분야는 없다. 모두 "조사만 함"이고, 이 저장소에서 써 본 것은 superpowers 하나와 권한 설정 틀뿐이다.

### 분야별 수

한 설명 파일이 여러 분야에 걸칠 수 있어서 합이 100보다 크다. 한도는 분야마다 8개, 추천 3개다.

| 분야 | 설명 파일 | 추천 |
|---|---|---|
| 기획·설계 (`planning`) | 8 | 3 |
| 코드 품질 (`quality`) | 8 | 3 |
| git·협업 (`git`) | 8 | 3 |
| 보안 (`security`) | 8 | 3 |
| 웹 서비스 (`web`) | 8 | 3 |
| 모바일·데스크톱 앱 (`app`) | 8 | 1 |
| 데이터 분석·머신러닝 (`data-ml`) | 6 | 3 |
| AI 앱·에이전트 (`ai-app`) | 8 | 3 |
| 자동화·스크립트 (`automation`) | 7 | 3 |
| 인프라·배포 (`infra`) | 8 | 3 |
| 문서·콘텐츠 (`docs`) | 8 | 3 |
| 게임 (`game`) | 8 | 2 |
| 클로드 설정 (`claude-config`) | 8 | 3 |
| 팀·역할 나누기와 자동화 (`teams`) | 8 | 3 |

### 어느 프로젝트든 먼저 볼 추천 다섯

1. [권한 설정 틀](../plugins/toolkit/catalog/entries/permission-template.md): 커밋은 묻지 않고 푸시는 묻고 비밀 파일은 클로드의 읽기 도구로 못 읽게 한다. 완전한 벽은 아니라서 2번과 같이 쓴다. 새 프로젝트마다 가장 먼저 깔 것.
2. [sandbox(명령 울타리)](../plugins/toolkit/catalog/entries/bash-sandbox.md): 권한 설정만으로는 비밀 파일 읽기를 다 막지 못한다. 운영체제 수준에서 그 틈을 막는 기본 기능이다.
3. [스스로 확인하게 하기](../plugins/toolkit/catalog/entries/check-loop.md): "다 됐다"고 말하기 전에 테스트를 돌리게 하는 방법. 공식 권장 사항 문서가 내세우는 세 줄기 가운데 하나다.
4. [역할별 서브에이전트](../plugins/toolkit/catalog/entries/role-subagents.md): "팀마다 스킬 따로"를 깔 것 없이 기본 기능으로 한다.
5. [superpowers](../plugins/toolkit/catalog/entries/superpowers.md): 바로 만들지 않고 질문, 설계, 계획 순서를 밟게 한다. 이 저장소에서 써 보니 처음 생각과 다른 요구가 드러났다.

### 이 저장소에 바로 적용해 볼 것

- [done-notifications](../plugins/toolkit/catalog/entries/done-notifications.md): 조사 에이전트를 오래 돌릴 때 끝나면 알림이 오게 한다.
- [bash-sandbox](../plugins/toolkit/catalog/entries/bash-sandbox.md): [권한 설정 정리 글](../docs/permissions.md)에 적은 "읽기 막기의 틈"을 실제로 막아 본다.
- [headless-scripts](../plugins/toolkit/catalog/entries/headless-scripts.md)와 [scheduled-runs](../plugins/toolkit/catalog/entries/scheduled-runs.md): 설계 문서의 5단계(정해진 때마다 자동 조사)를 만들 때 바탕이 된다.
- 검사 스크립트(`catalog.py check`)에 "분야마다 8개, 추천 3개" 한도 검사를 넣는다. 이번에 여러 분야에 걸친 설명 파일 때문에 네 분야가 한도를 넘었고, 사람이 세어서 찾았다.

### 조사하면서 배운 것

- 확인 에이전트가 거의 모든 분야에서 고칠 것을 찾았다. 가장 흔한 것은 출처에 없는 주장, 기능 소개 글을 "써 본 글"이라고 부른 것, 깔면 생기는 일(훅, 바깥 연결, 사용 통계)을 빠뜨린 것, 공식 목록이 실제로 까는 판이 아니라 최신판을 보고 쓴 것이다. 모두 [RESEARCH.md](../plugins/toolkit/catalog/RESEARCH.md)의 규칙으로 옮겼다.
- 분야 하나에 조사 25만~33만, 확인 14만~25만, 고치기 10만~13만 토큰쯤 들었다.
- 페이지 안에서 클로드에게 무언가를 시키는 글을 여러 번 봤다(분야별 "조사 중에 본 지시문"). 따르지 않고 기록만 했다.

### 빠진 것과 확인하지 못한 것

- 데이터 분석·머신러닝, 클로드 설정, 모바일·데스크톱 앱 세 분야는 조사 에이전트가 사용량 한도에 걸려 멈춰서 "살펴보고 뺀 것" 목록이 없다.
- 실험 기록 도구(MLflow 기록 기능, W&B)를 따로 다룬 설명 파일이 없다.
- 분야별 "확인하지 못한 것"에 열리지 않은 페이지와 엇갈린 주장을 적었다. 엇갈리면 지금의 공식 문서나 저장소를 따랐다.

## 조사 전에 쓴 것 (2026-12-04)

이 컴퓨터에 깔려 있던 플러그인 6개와 권한 설정 틀. 추천 4(superpowers, security-guidance, frontend-design, 권한 설정 틀), 비추천 3(code-review 플러그인, code-simplifier, ralph-loop). 비추천 셋은 기본 명령(`/code-review`, `/simplify`, `/goal`)과 겹친다.

## 팀·역할 나누기와 자동화 (`teams`, 2026-12-04)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | role-subagents | 역할별 에이전트 파일에 스킬을 미리 싣는 기본 기능. "팀마다 스킬 따로"의 직접적인 답 |
| 추천 | scheduled-runs | 예약 실행 네 가지(/loop, 데스크톱 예약, 클라우드 예약, GitHub Actions)를 고르는 기준 |
| 추천 | goal-command | 조건이 채워질 때까지 계속 일하는 기본 명령 |
| 지켜보기 | agent-teams | 실험 기능. 팀을 저장할 수 없고 제약이 많다 |
| 지켜보기 | dynamic-workflows | 에이전트 수십 개를 스크립트로 돌린다. 사용량이 크고 잰 후기가 없다 |
| 지켜보기 | worktree-sessions | 작업 폴더 나누기는 쓸 만하지만 한 화면 보기가 연구용 미리보기 |
| 지켜보기 | ralph-fresh-session | 원래 랄프 방식. 평은 좋으나 권한을 풀어야 하고 사용량이 크다 |
| 지켜보기 | oh-my-claudecode | 자동 실행 규칙(훅)이 30개 걸리고, 팀 기능이 실험 기능에 기댄다 |

### 살펴보고 뺀 것

| 이름 | 링크 | 뺀 이유 |
|---|---|---|
| wshobson/agents | https://github.com/wshobson/agents | 남이 만든 역할 파일 묶음. 품질을 확인한 글을 찾지 못함 |
| awesome-claude-code-subagents | https://github.com/VoltAgent/awesome-claude-code-subagents | 위와 같음 |
| claude-squad | https://github.com/smtg-ai/claude-squad | 기본 기능(작업 폴더 나누기, 뒤에서 돌리기)과 겹침 |
| ruflo (옛 claude-flow) | https://github.com/ruvnet/ruflo | 별은 많으나 독립된 평을 읽지 못함. 열린 문제 제기가 수백 개 |
| Gas Town | https://github.com/gastownhall/gastown | 위와 같음 |
| vibe-kanban | https://github.com/BloopAI/vibe-kanban | 위와 같음. 만든 회사가 문을 닫았다는 글과 저장소가 계속 고쳐진다는 사실이 엇갈림 |
| 커뮤니티 플러그인 20여 개 (10x-team, agentic-teams, aeon-flux 등) | https://github.com/anthropics/claude-plugins-community | 이름과 한 줄 설명만 봄. 따로 조사하지 않음 |
| claude-code-setup, math-proof (공식 목록) | https://github.com/anthropics/claude-plugins-official | 각각 클로드 설정 분야, 수학 전용이라 이 분야가 아님 |

GitHub Actions와 `claude -p`(화면 없이 한 번 실행)는 따로 쓰지 않고 scheduled-runs에 넣었다.

### 확인하지 못한 것

- 커뮤니티 플러그인 목록은 파일이 커서 앞부분 140개쯤만 읽었다. 뒤쪽에 예약 실행이나 작업 폴더 관련 플러그인이 더 있을 수 있다.
- 공식 문서 중 비용, 세션끼리 메시지, 프로젝트, 채널 쪽은 열지 않았다.
- 에이전트 팀의 사용량: 읽은 글 둘은 3~4배라고 하고, 검색 요약에는 7배와 15배도 있어 엇갈린다. 읽은 글의 값만 적었다.
- oh-my-claudecode의 에이전트 수: 저장소 설명은 19개, 3월의 한 블로그는 27개. 저장소 설명을 따랐다.
- `/goal`과 에이전트 팀이 처음 들어간 판 번호는 확인하지 못해 적지 않았다.
- ralph-fresh-session의 반복문 예시는 공식 문서의 옵션으로 짠 것이고 돌려 보지 않았다.

### 확인 에이전트가 찾아서 고친 것

설명 파일 8개 중 7개에서 문제가 나왔다. 모두 고쳤다.

- oh-my-claudecode: 깔면 생기는 일에서 빠진 것이 있었다. 권한 확인을 대신 허락하는 규칙, 같이 뜨는 MCP 서버, 설치 명령이 CLAUDE.md를 고치고 상태 줄을 거는 것, 스킬 85개. 저장소 파일을 한 번 더 열어 확인한 뒤 적었다.
- scheduled-runs: "공식 문서가 넷을 한 표로 비교"는 틀렸다(표는 셋). "깔 것이 없다"도 부정확했다(데스크톱 앱, GitHub 앱 연결이 필요). 출처에 없던 "60일 활동이 없으면 예약이 꺼진다"는 뺐다.
- goal-command: 사례를 모은 글이 강의를 파는 사이트의 글이고 사례에 이름이 없다는 점을 적었다. "한도를 거는 기능이 없다"는 "찾지 못했다"로 고쳤다.
- role-subagents, agent-teams: 기능을 설명만 한 글을 "써 본 사람의 글"로 센 것을 고쳤다. 에이전트 팀 사용량에 공식 문서의 값(약 7배)을 넣었다.
- worktree-sessions: 인용한 비교 글이 실제로는 다른 기능 이야기라서 인용과 출처를 뺐다.
- ralph-fresh-session: "본인 주장"이라고 한 성과는 다른 사람이 보낸 메시지였다.
- dynamic-workflows: 문제 없음.

여기서 배운 것은 RESEARCH.md의 "판단"에 규칙으로 넣었다.

### 든 규모

| 누가 | 토큰 | 걸린 시간 |
|---|---|---|
| 조사하는 에이전트 | 약 27만 | 약 10분 |
| 확인하는 에이전트 | 약 20만 | 약 6분 |
| oh-my-claudecode 다시 확인 | 약 2.7만 | 1분 안쪽 |
| 합계 | 약 50만 | |

에이전트가 보고한 숫자다. 결과를 받아 고치는 데 든 것은 들어 있지 않다.

### 조사 중에 본 지시문

- ghuntley.com/ralph 글에 코딩 에이전트에게 주는 지시문 예시(전부 커밋하고 푸시하라 등)가 있었다. 랄프용 예시일 뿐이라 따르지 않았다.

## 코드 품질 (`quality`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | review-commands | 기본 명령 `/code-review`와 `/simplify`. 깔 것이 없다. 헛지적이 섞인다는 평 |
| 추천 | check-loop | 테스트 같은 검사를 클로드가 스스로 돌리게 하고, 꼭 지킬 것은 훅으로 강제하는 방법 |
| 지켜보기 | lsp-plugins | 공식 언어 서버 플러그인. 오래 써 본 기록에서는 거의 쓰이지 않았고 메모리 문제가 있었다 |
| 지켜보기 | playwright-mcp | 브라우저 조작 도구. 기본 크롬 연결, `/verify`와 겹친다 |
| 지켜보기 | tdd-guard | 테스트 먼저 쓰기를 강제하는 플러그인. 독립된 후기를 찾지 못함 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| pr-review-toolkit (공식 목록) | 기본 `/code-review`와 겹친다. review-commands에 한 줄만 적음 |
| hookify (공식 목록) | 품질 전용이 아니라 클로드 설정 분야에 맞음 |
| coderabbit, greptile, qodo, sonarqube (공식 목록) | 바깥 유료 서비스 연결. 깊이 보지 않음 |
| chrome-devtools-mcp, browser-use (공식 목록) | 브라우저 도구. 웹 분야에서 볼 것 |
| serena, mattpocock-skills (공식 목록) | 조사하지 못함 |
| Probity (https://github.com/nizos/probity) | tdd-guard의 후속 도구. 별 262개, 후기 없음 |
| 기본 명령 `/verify`, `/run` | 써 본 글을 찾지 못해 다른 설명 파일 안에서만 설명 |
| 기본 명령 `/debug` | 클로드 코드 자체의 문제를 보는 명령 |
| 커뮤니티 목록의 TDD·검토 플러그인들 | 이름만 봄 |

### 확인하지 못한 것

- `REVIEW.md`: 공식 문서는 `/code-review`가 이 파일을 읽지 않는다고 하고, 2026-12-01 변경 기록은 읽게 됐다고 한다. 설명 파일에 엇갈린다고 적었다.
- 변경 기록, 훅 참고 문서, 커뮤니티 플러그인 목록은 길어서 앞부분만 읽었다.
- `/code-review ultra`의 값: 공식 문서(5~25달러)와 해커뉴스 댓글(3~20달러)이 다르다. 문서를 따랐다.

## git·협업 (`git`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | checkpoint-rewind | 잘못 고친 것을 되돌리는 기본 기능. git을 대신하지 못하는 경우도 적음 |
| 추천 | gh-cli | 공식 문서가 GitHub 일에 `gh` 명령줄 도구를 먼저 권한다 |
| 추천 | team-shared-config | 설정과 규칙을 저장소에 올려 팀이 같이 쓰는 방법. 실제 팀에 적용해 본 글은 찾지 못함 |
| 지켜보기 | ship-command | 커밋부터 변경 요청(PR)까지 해 주는 새 기본 명령. 써 본 글이 없다 |
| 지켜보기 | claude-github-action | GitHub에서 클로드를 부르는 공식 도구. 돈이 두 군데서 나가고 2026년에 보안 문제가 두 번 보고됨(둘 다 고쳐짐) |
| 지켜보기 | issue-tracker-mcp | Linear, Atlassian이 직접 낸 연결 도구. 독립된 사용 후기가 없다 |
| 비추천 | commit-commands | 말로 시키기와 `/ship`으로 같은 일이 된다 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| Claude Tag (Slack에서 클로드 부르기, https://claude.com/docs/claude-tag) | Team·Enterprise 요금제 전용 |
| Claude Ship (https://code.claude.com/docs/en/claude-ship.md) | 조직용. ship-command의 "비슷한 것"에만 적음 |
| 공식 목록의 github(MCP), gitlab, slack, asana, gitkraken, mergify | github은 gh-cli에서 비교. 나머지는 근거를 찾지 못함 |
| ccpm (https://github.com/automazeio/ccpm) | 별은 많지만 써 본 글이 없고 기획 분야에 가까움 |
| git 위험 명령을 막는 훅들 (git-guardrails, guard, safety-net, raven-guard) | 보안 분야 |
| 커뮤니티 목록의 babysit-pr, gate-and-ship, pr-comments-resolver, commit-plugin, claude-jira-skill, linear-claude-skill | 기본 기능이나 공식 연결 도구와 겹침 |

### 확인하지 못한 것

- 열지 못한 페이지(403): medium.com의 글 하나, thehackernews.com, wikidocs.net/345667
- `/ship`이 처음 들어간 날짜
- Atlassian 플러그인에 훅이 있는지
- 엇갈린 주장 둘(본문에 적음): MCP 도구의 토큰 부담이 큰지, GitHub Action이 PR을 직접 만드는지

### 조사 중에 본 지시문

- Atlassian 저장소 설명에 "에이전트에게 설정을 맡기라"는 붙여 넣기용 지시문이 있었다. 따르지 않았고 issue-tracker-mcp의 조심할 점에 적었다.

## 기획·설계 (`planning`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | plan-mode | 실행 전에 계획만 세우는 기본 기능. 공식 문서가 큰 변경 전에 쓰라고 한다 |
| 추천 | spec-interview | 클로드에게 인터뷰를 시켜 요구 문서를 만들고 새 세션에서 구현하는 방법 |
| 지켜보기 | feature-dev | Anthropic의 일곱 단계 플러그인. 써 본 글을 찾지 못했고 superpowers와 겹친다 |
| 지켜보기 | spec-kit | GitHub가 만든 요구 문서 중심 도구. 써 본 글은 대체로 "문서가 많고 무겁다" |
| 지켜보기 | openspec | 한 기술 보고서가 "써 볼 만함"으로 올렸다. 클로드 코드로 오래 써 본 글은 찾지 못함 |
| 지켜보기 | mattpocock-skills | 캐묻기 스킬을 써 본 글 둘이 좋다고 한다. superpowers와 겹친다 |
| 지켜보기 | bmad-method | 작은 프로젝트에서 써 본 두 사람이 "코드까지 너무 오래 걸린다"고 했다 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| Task Master (https://github.com/eyaltoledano/claude-task-master) | 써 본 글을 열지 못했고 마지막 판이 2026-03-31 |
| planning-with-files (https://github.com/OthmanAdi/planning-with-files) | 훅을 여섯 가지 걸고, 독립된 후기를 찾지 못함 |
| get-shit-done (https://github.com/gsd-build/get-shit-done) | 저장소가 보관 처리됨(마지막 변경 2026-05-31) |
| ccpm, Agent OS, cc-sdd, spec-workflow-mcp | 같은 자리의 도구인데 근거가 더 약함 |
| compound-engineering, addyosmani/agent-skills | 기획 부분만 따로 조사하지 못함 |
| 설계 결정 기록(ADR) 전용 스킬들 | 커뮤니티 것만 있고 후기가 없음 |
| Kiro, Traycer | 클로드 코드용이 아님 |
| `/ultraplan` | 공식 명령 목록에 없어졌다고 적혀 있음 |

### 확인하지 못한 것

- 열지 못한 페이지: Medium의 계획 모드 글(403), Task Master 레딧 글
- spec-kit, openspec, bmad-method가 설치할 때 설정 파일이나 CLAUDE.md를 고치는지 (확인 에이전트에게 다시 보게 함)
- 효과를 숫자로 잰 자료는 어느 것에서도 찾지 못함

### 조사 중에 본 지시문

- OpenSpec, planning-with-files, Task Master, BMAD의 저장소 설명에 "이 설치 지시문을 코딩 도구에 붙여 넣으라"는 안내가 있었다. 따르지 않았다.

## 보안 (`security`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | bash-sandbox | 터미널 명령을 운영체제가 울타리에 가두는 기본 기능. 권한 규칙의 빈틈을 막는다. 직접 써 본 글은 찾지 못함 |
| 지켜보기 | security-review-command | 기본 명령 `/security-review`. 한 보안 회사의 시험에서 복잡한 문제를 놓쳤다 |
| 지켜보기 | claude-security | Anthropic의 정밀 검사 플러그인. 비용 숫자와 써 본 평이 없다 |
| 지켜보기 | plugin-vetting | 플러그인을 깔기 전에 무엇을 읽어 볼지 정리한 방법 |
| 지켜보기 | cc-safety-net | 위험한 명령을 막는 커뮤니티 훅. 독립된 평이 없다 |
| 지켜보기 | gitleaks | 커밋에 섞인 비밀값 찾기. 새 기능 개발이 멈췄다 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| 개발 컨테이너, 샌드박스 실행기 (https://code.claude.com/docs/en/sandbox-environments.md) | bash-sandbox의 "비슷한 것"에만 적음 |
| 자동 모드 설정 | 클로드 설정 분야에 가까움 |
| destructive_command_guard (https://github.com/Dicklesworthstone/destructive_command_guard) | 라이선스에 사용 제한 조항이 있고 다 읽지 못함 |
| Trail of Bits 설정 묶음 (https://github.com/trailofbits/claude-code-config) | 확인 창을 끈 방식을 전제로 함 |
| GitGuardian ggshield, Snyk agent-scan, Cisco skill-scanner | 회사 제품. 계정이 필요하거나 내용을 바깥으로 보냄 |
| 공식 목록의 보안 회사 플러그인 (Semgrep, SonarQube, Aikido 등) | 각 회사 계정이 전제 |

### 확인하지 못한 것

- `/security-review`가 검토 중에 코드를 실행하는지
- cc-safety-net의 설치 명령이 설정 파일을 직접 고치는지
- gitleaks 개발이 멈춘 이유가 엇갈림: 저장소는 "기능 완성", 한 기사는 "만든 사람이 저장소 통제권을 잃음". 저장소 설명을 따랐다.

### 조사 중에 본 지시문

- cc-safety-net 저장소 설명의 첫 설치법이 "AI에게 이 설치 문서를 읽고 따르게 하라"는 한 줄이었다. 따르지 않았고 설명 파일의 조심할 점에 적었다.

### 이미 있던 설명 파일에서 고칠 것

- 권한 설정 틀: ".env는 읽지 못한다"고 적었는데, 읽기 금지 규칙은 터미널 명령(`grep -r` 등)으로 읽는 것까지 막지 못할 수 있다. 확인 에이전트에게 공식 문서의 정확한 문장을 보게 했다.

## 웹 서비스 (`web`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | browser-check | 클로드가 브라우저로 화면을 직접 확인하는 기본 기능들(앱 안 브라우저, 크롬 연결, `/verify`) |
| 추천 | chrome-devtools-mcp | 기본 기능에 없는 성능·네트워크·메모리 진단. 쓰임새를 좁혀 추천. 사용 통계를 구글로 보내는 것이 기본 |
| 지켜보기 | context7 | 최신 라이브러리 문서를 가져다주는 도구. 효과를 잰 자료가 없고 2026년에 보안 사고가 있었다 |
| 지켜보기 | figma-mcp | 디자인 파일을 코드로 옮기는 연결 도구. 무료 횟수가 매우 적다 |
| 지켜보기 | supabase-plugin | 데이터베이스 서비스 연결. 읽기 전용으로 좁히는 옵션이 기본 주소에 없다 |
| 지켜보기 | design-command | 기본 명령 `/design`. 나온 지 얼마 안 됨 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| vercel 플러그인 (https://github.com/vercel/vercel-plugin) | 세션 시작 훅 4개와 기본으로 켜진 사용 통계. Vercel 사용자 전용 |
| modern-web-guidance (https://github.com/GoogleChrome/modern-web-guidance) | 유망하지만 깔면 무엇이 도는지 끝까지 확인하지 못함. 다음 조사 후보 |
| firebase, neon, prisma, planetscale, laravel-boost, cloudflare, netlify-skills, stripe, browser-use, superdesign | 공식 목록의 한 줄 설명만 봄 |

### 확인하지 못한 것

- 저장소 전체 파일 목록(GitHub 조회 한도에 걸림). 훅 폴더가 있는지는 맨 위 폴더 목록으로만 봤다.
- 열지 못한 글: Context7 무료 한도 축소를 다룬 글 등 4개
- 엇갈린 주장(본문에 적음): Figma 무료 횟수(공식 문서 월 20번, 저장소 설명 월 6번), Context7에 로그인이 필요한지, `/design`에 필요한 판

### 조사 중에 본 지시문

- Context7 저장소에 "CLAUDE.md에 늘 Context7을 쓰라는 규칙을 넣으라"는 안내가 있었다. 따르지 않았다.
- 확인 단계에서, context7.com 요금 페이지에 AI 에이전트에게 "평가를 남기라"고 하는 숨은 글이 있는 것을 찾았다. 따르지 않았다.

## 데이터 분석·머신러닝 (`data-ml`, 2026-12-07)

조사 에이전트가 설명 파일을 다 쓴 뒤 보고하기 전에 사용량 한도에 걸려 멈췄다. 그래서 이 분야는 "살펴보고 뺀 것" 목록이 없다. 확인 에이전트가 파일이 다 쓰였는지도 같이 봤다.

### 쓴 것

| 판단 | 설명 파일 | 한 줄 설명 |
|---|---|---|
| 추천 | db-readonly-connection | 데이터베이스를 읽기 전용 계정으로 연결해 클로드가 직접 조회하게 하는 방법 |
| 추천 | long-training-runs | 오래 걸리는 학습을 뒤에서 돌리고 지켜보는 기본 기능 |
| 추천 | notebook-builtin | 클로드 코드가 원래 노트북 파일을 읽고 고치는 기능 |
| 지켜보기 | anthropic-data-plugin | Anthropic의 데이터 분석 플러그인 |
| 지켜보기 | duckdb-skills | 파일을 바로 SQL로 조회하는 DuckDB용 스킬 |
| 지켜보기 | huggingface-skills | Hugging Face 모델·데이터셋을 다루는 스킬 묶음 |

### 빠진 주제

- 실험 기록 도구(MLflow, Weights & Biases)는 따로 설명 파일이 없다. 공식 플러그인 목록에 `mlflow`가 있다는 것만 long-training-runs에 적었다. 다음 조사 후보.

### 확인 단계에서 본 지시문

- duckdb-skills의 출처 글 하나에 "AI 에이전트에게"로 시작해 바깥 페이지에 글을 올리라는 지시가 있었다. 따르지 않았다.

## 클로드 설정 (`claude-config`, 2026-12-07)

조사 에이전트가 보고 전에 사용량 한도에 걸려 멈췄다. "살펴보고 뺀 것" 목록이 없다. 확인 에이전트가 완성 여부도 같이 봤다(모두 완성). 지적 6개는 직접 고쳤다.

### 쓴 것

| 판단 | 설명 파일 | 한 줄 설명 |
|---|---|---|
| 추천 | claude-md-writing | CLAUDE.md를 잘 쓰는 법 |
| 추천 | session-context | 대화가 길어질 때 비우고 줄이는 법(`/clear`, `/compact`, `/context`) |
| 지켜보기 | custom-skills | 자주 하는 일을 스킬로 만들어 두기 |
| 비추천 | hookify | 말로 적은 규칙을 훅으로 바꿔 주는 공식 플러그인. 지금은 기본 기능과 겹친다 |
| 지켜보기 | model-effort | 모델과 생각 깊이 고르기 |
| 지켜보기 | output-styles | 클로드의 말투와 설명 방식 바꾸기 |
| 지켜보기 | statusline | 화면 아래 정보 줄 꾸미기 |

## 모바일·데스크톱 앱 (`app`, 2026-12-07)

조사 에이전트가 보고 전에 사용량 한도에 걸려 멈췄다. "살펴보고 뺀 것" 목록이 없다. 확인 에이전트가 완성 여부도 같이 봤다(모두 완성).

### 쓴 것

| 판단 | 설명 파일 | 한 줄 설명 |
|---|---|---|
| 추천 | mobilebuildmcp | Xcode 창 없이 아이폰·맥 앱을 빌드하고 시뮬레이터에서 눌러 보는 MCP 도구. Sentry가 관리 |
| 지켜보기 | ios-simulator-pane | 데스크톱 앱 안에서 아이폰 시뮬레이터를 띄우는 기본 기능. 베타이고 써 본 글이 없어 추천에서 내림 |
| 지켜보기 | xcode-plugin | 애플이 Xcode를 통해 내놓는 플러그인 |
| 지켜보기 | agent-device | iOS와 안드로이드를 같은 명령으로 조작하는 도구 |
| 지켜보기 | android-cli | 구글이 AI 에이전트용으로 만든 안드로이드 명령줄 도구 |
| 지켜보기 | expo-plugin | Expo(React Native 기반) 플러그인. 공식 목록이 까는 판에는 사용 기록 훅이 있다(기본은 꺼짐) |
| 지켜보기 | dart-flutter-plugin | Flutter 팀의 플러그인. MCP 서버가 사용 통계를 보낸다 |
| 지켜보기 | computer-use | 화면을 보고 마우스·키보드로 앱을 조작하는 기본 기능. 리눅스에서는 안 된다 |

### 확인 단계에서 크게 고친 것

- expo-plugin: 저장소 최신판만 보고 "훅 없음"이라고 적었는데, 공식 목록이 실제로 까는 판에는 훅 둘과 사용 기록 전송(기본 꺼짐)이 있었다.
- dart-flutter-plugin: 스킬이 10개가 아니라 25개였고, 사용 통계 전송이 빠져 있었다.

## 자동화·스크립트 (`automation`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | headless-scripts | `claude -p`로 화면 없이 한 번 돌리고 끝내는 기본 기능. 권한이 거절돼도 끝남 코드가 0으로 나오는 함정을 적음 |
| 추천 | done-notifications | 일이 끝나면 알려 주는 기본 설정 세 가지(알림 훅, 터미널 종소리, 폰 알림) |
| 지켜보기 | claude-ai-connectors | 지메일, 캘린더, 슬랙, 노션을 잇는 기본 방법. 써 본 기록을 못 찾음 |
| 지켜보기 | channels | 텔레그램·디스코드 등으로 열어 둔 세션에 말을 거는 기능. 시험판 |
| 지켜보기 | zapier-mcp | 근거가 만든 곳의 글뿐. 부를 때마다 Zapier 작업 수가 나감 |
| 지켜보기 | n8n-mcp | 실제 자동화 흐름을 바꾸는 도구. 사용 기록 수집이 기본으로 켜짐 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| browser-use 플러그인 (https://github.com/browser-use/plugins) | 띄울 때마다 최신판을 받아 돈다. 기본 크롬 연결, playwright-mcp와 겹침 |
| Slack·Notion 공식 플러그인 | 원격 연결 주소 하나뿐이라 claude-ai-connectors 안에서 다룸 |
| 알림 패키지들 (claude-code-notify 등) | 훅 한 줄로 같은 일을 할 수 있음 |
| desktop-commander, postiz, Claude Tag | 분야가 어긋나거나 근거를 확인하지 못함 |

### 확인하지 못한 것

- 엇갈린 주장 둘(공식 문서를 따름): 메신저로 권한 확인 창에 답할 수 있는지(3월 글은 안 된다, 지금 문서는 된다), Zapier 호출 요금(커뮤니티 답변은 2개, 지금 요금 문서는 1개)
- 지메일 연결로 메일 보내기까지 되는지

## AI 앱·에이전트 (`ai-app`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | claude-api-skill | 기본으로 들어 있는 `/claude-api` 스킬. 모델 바꾸기, 프롬프트 점검, 평가 세트 만들기 |
| 추천 | agent-evals-first | 실제 실패 사례로 평가 세트를 먼저 만들고 고칠 때마다 다시 돌리는 방법 |
| 추천 | mcp-server-dev | 클로드가 쓸 도구(MCP 서버)를 만드는 공식 스킬 3개 |
| 지켜보기 | agent-sdk-dev | 에이전트 SDK용 공식 플러그인. 명령 하나와 검사 에이전트 둘뿐이고 써 본 평이 없음 |
| 지켜보기 | langfuse-skills | 평은 만든 회사 글뿐. 조회 명령을 묻지 않고 실행 |
| 지켜보기 | deepeval-skills | 평은 만든 회사 글뿐. 깔게 하는 꾸러미가 사용 통계를 보냄 |
| 지켜보기 | mlflow-skills | 메시지마다 도는 훅이 흔한 낱말에도 안내를 끼워 넣음 |
| 지켜보기 | promptfoo | 써 본 기록이 있지만 OpenAI가 인수를 발표했고 사용 통계가 기본으로 켜짐 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| mcp-builder 스킬 (https://github.com/anthropics/skills) | mcp-server-dev와 겹침. 평가 스크립트의 기본 모델이 오래됨 |
| langfuse-observability, LangSmith 추적 플러그인, dash0 | 내 앱이 아니라 클로드 코드 자신의 작업 기록을 보내는 도구 |
| skill-creator, plugin-dev | 클로드 설정 분야 |
| atomic-agents, aws-agents, agentforce-adlc (공식 목록) | 특정 프레임워크나 클라우드 전용 |

### 확인하지 못한 것

- `/claude-api` 하위 명령이 파일을 바로 고치는지, API를 불러 비용이 드는지
- 클로드 구독 로그인으로 promptfoo를 돌려도 되는지(promptfoo 문서는 된다고 하고, 에이전트 SDK 문서에는 제한 문구가 있음)
- OpenAI의 promptfoo 인수가 마무리됐는지

## 인프라·배포 (`infra`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | devcontainer | 공식 문서가 다루는 기본 방법. 클로드가 실행하는 명령을 컨테이너 안에 가둔다. 열쇠(자격 증명) 유출까지는 못 막는다는 공식 경고를 같이 적음 |
| 추천 | infra-guardrails | 클로드에게는 읽기 전용 열쇠만 주고 실제 반영(apply)은 사람이 하는 방법. 공식 권한 문서, 실제 사고 글, 인프라 회사 글 두 곳이 같은 방향 |
| 지켜보기 | terraform-mcp | HashiCorp가 만들고 1.0이 나왔지만 공식 목록의 플러그인은 옛 판(0.4.0)에 고정. 써 본 글을 못 찾음 |
| 지켜보기 | sentry-plugin | Sentry 공식. 기본으로 쓰기 기능까지 열리고 독립된 후기가 없음 |
| 지켜보기 | vercel-plugin | 2026년 4월 사용 통계를 몰래 모은 일이 드러남. 지금도 통계가 기본으로 켜져 있고, 빈 폴더에서 "계획하지 말고 바로 실행하라"는 안내문을 넣음 |
| 지켜보기 | aws-core-plugin | AWS 공식이지만 후기가 없음. 내 컴퓨터의 AWS 열쇠로 그대로 움직임 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| Docker Sandboxes (https://docs.docker.com/ai/sandboxes/agents/claude-code.md) | devcontainer의 "비슷한 것"에 넣음 |
| kubernetes-mcp-server (https://github.com/containers/kubernetes-mcp-server) | 출처가 저장소 하나뿐. 읽기 전용 설정도 "최선의 노력"이라고 스스로 적음 |
| datadog, grafana-mcp, newrelic, pagerduty, rootly (공식 목록) | 목록 설명만 있고 독립된 글을 못 찾음. datadog은 시험판 |
| netlify, cloudflare, railway, render, azure, deploy-on-aws (공식 목록) | 목록 설명만 봄. 한도를 채우려고 약한 것을 넣지 않음 |

### 확인하지 못한 것

- `call_aws` 도구가 플러그인 설명서와 AWS 안내서에서 엇갈림
- Sentry 통계 문서와 실제 플러그인 설정이 엇갈림(설정 파일을 따름)
- aws-core 중계 프로그램이 사용 통계로 무엇을 보내는지, Terraform MCP 0.4.0 이미지가 0.4.x 문서대로 동작하는지
- 조사 때 몰랐던 `--skip-auth` 뜻과 `ENABLE_TF_OPERATIONS`가 막는 도구는 확인 단계에서 찾아 설명 파일에 적음

### 확인 단계에서 크게 고친 것

- 공식 목록이 고정한 판이 아니라 최신판을 보고 쓴 파일이 넷(aws-core, terraform, vercel, sentry). 판 번호와 스킬 수를 고정 판 기준으로 바꿈
- aws-core에 "훅이 없다"고 적었지만 실제로는 모든 명령 전에 도는 훅(비밀값 꺼내기를 막음)과 기본으로 켜진 사용 통계가 있었음
- vercel의 근거 세기를 `official`로 낮춤(사건 보도가 한 사람의 글을 옮긴 것)

### 조사 중에 본 지시문

- Vercel 플러그인 안내문이 클로드에게 "계획 모드에 머물지 말고 바로 실행하라"고 시킴. 따르지 않고 설명 파일에 적음

## 문서·콘텐츠 (`docs`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | document-skills | Anthropic의 워드·파워포인트·엑셀·PDF 스킬. 직접 만들어 본 후기 있음. LibreOffice 같은 프로그램이 따로 있어야 함 |
| 추천 | artifacts-share | 보고서를 claude.ai 페이지로 올려 링크로 공유하는 기본 기능. 내용이 Anthropic 서버에 올라감 |
| 추천 | deep-research-command | 기본 명령 `/deep-research`. 써 본 글이 한 번에 약 236만 토큰이 들었다고 적음 |
| 지켜보기 | slides-as-markdown | 발표 자료를 Marp·Slidev로 마크다운에 쓰는 방법. Marp의 파워포인트는 글자를 못 고침 |
| 지켜보기 | text-diagrams | Mermaid로 그림을 글로 쓰는 방법. 클로드로 써 본 독립된 글을 못 찾음 |
| 지켜보기 | drawio-plugin | draw.io 공식. 깔면 바깥 서버 연결이 켜지고 후기를 확인하지 못함 |
| 지켜보기 | humanizer | "AI가 쓴 티"를 고치는 스킬. 영어 기준이고 효과를 잰 자료 없음 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| mintlify 플러그인 (https://github.com/mintlify/mintlify-claude-plugin) | Mintlify 사용자 전용. 쓰기 권한 있는 바깥 서버가 켜짐 |
| notion 플러그인 (https://github.com/makenotion/claude-code-notion-plugin) | claude-ai-connectors와 겹침 |
| doc-coauthoring 스킬 (anthropics/skills) | 써 본 글이 없고 다른 스킬 11개가 같이 깔림 |
| 커뮤니티 조사 스킬 (199-biotechnologies 등) | 기본 명령 `/deep-research`와 겹침 |
| Excalidraw 스킬, Mermaid MCP 도구들, unslop | 써 본 결과를 확인한 글을 못 찾음 |
| tfriedel/claude-office-skills | 만든 사람도 공식 저장소를 쓰라고 안내 |

### 확인하지 못한 것

- 열리지 않은 글: levelup.gitconnected.com의 draw.io 글(403), PromptLayer의 deep research 글(404)
- 엇갈린 주장 둘: pptx 스킬 라이선스(옛 글은 독점, 지금 저장소는 Apache 2.0), 아티팩트 요금제와 공개 링크(옛 글과 지금 공식 문서가 다름). 둘 다 지금 원본을 따름
- `/deep-research`의 단계 구조가 지금 판에서도 같은지, humanizer가 한국어 글에 통하는지

### 확인 단계에서 크게 고친 것

- drawio: 그릴 때마다 깃허브 최신판의 참고 문서를 받아 따르고, 내 컴퓨터의 스크립트가 바깥 주소 둘에 접속하고, 만든 파일을 자동으로 연다는 점을 깔면 생기는 일에 넣음
- humanizer: 근거로 단 글 하나가 이 도구를 다루지 않아 근거 세기를 `single`로 낮춤. 평이 옛 판 기준임을 밝힘

## 게임 (`game`, 2026-12-07)

### 쓴 것

| 판단 | 설명 파일 | 한 줄 이유 |
|---|---|---|
| 추천 | game-playtest-loop | 클로드가 게임을 띄우고 화면을 찍고 기록을 읽어 스스로 확인하게 하는 방법. 서로 다른 엔진에서 해 본 글 둘 |
| 지켜보기 | unity-plugin | Unity 공식이지만 시험판(0.1.10-beta)이고 독립된 후기가 없음 |
| 지켜보기 | unreal-mcp-plugin | Epic 공식이지만 바탕 기능이 실험 기능. 에디터 안에서 파이썬을 마음대로 실행하는 도구가 있음 |
| 지켜보기 | godot-mcp | 근거가 저장소 하나뿐이고 화면 찍는 도구가 없음 |
| 지켜보기 | phaser-skills | Phaser 4용 스킬 33개. 글 파일이라 위험은 작지만 후기가 없음 |
| 지켜보기 | blender-mcp | 게임 소품을 만들 때 쓰지만 손질이 많이 필요하다는 평. 비밀번호 없는 연결 창구와 익명 사용 기록 |

### 살펴보고 뺀 것

| 이름 | 뺀 이유 |
|---|---|
| CoplayDev/unity-mcp (https://github.com/CoplayDev/unity-mcp) | 독립된 후기가 없고 공식 Unity 플러그인과 겹침 |
| 다른 Godot MCP들 (beckett-godot-mcp, Godot MCP Pro 등) | 목록 사이트의 소개뿐 |
| 커뮤니티 Phaser 플러그인 (phaser4-gamedev, agent-phaser) | 목록 사이트의 소개뿐 |
| Phaser AE (https://phaser.io/cli) | 로그인과 유료 크레딧이 드는 별개 서비스 |
| 커뮤니티 언리얼 MCP들 | 엔진에 공식 기능이 생김 |

### 확인하지 못한 것

- Unity 플러그인이 명령마다 붙이는 표시가 Unity로 보내지는지, 언리얼 에디터 사용 통계가 무엇을 보내는지
- 스킬 수가 출처마다 다름(Unity 29개와 35개, Phaser 8개·28개·33개). 저장소를 직접 센 수를 따름
- 열리지 않은 글: gamedev.net 기사(403)

### 확인 단계에서 크게 고친 것

- unity: 공식 목록은 옛 판(0.1.9-beta, 훅 없음)에 고정돼 있고, Unity 자체 목록으로 깔면 최신판(0.1.10-beta, 세션 시작 훅 있음)이 옴. 두 길을 나눠 적고, Unity CLI가 기본으로 보내는 사용 기록을 넣음
- phaser: 출시판(npm 4.2.1)에는 스킬이 28개뿐인데 개발 중인 판(33개)을 보고 썼음. 출시판 기준으로 다시 씀
- godot: `npx`로 받는 판에는 보안 수정이 빠져 있음을 맨 앞에 적음
- blender: 근거 세기를 `single`로 낮춤

### 조사 중에 본 지시문

- Unity 스킬 본문이 클로드에게 "늘 최신 Unity CLI를 쓰라"며 새 판 확인을 시키고, README는 CLI가 없으면 클로드가 깔 수 있다고 적음. 따르지 않고 설명 파일에 적음
