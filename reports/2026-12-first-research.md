# 첫 조사 기록 (2026년 12월)

목록을 처음 채우면서 한 조사의 기록이다. 분야마다 무엇을 썼고, 무엇을 살펴보고 뺐고, 무엇을 확인하지 못했는지 적는다. 설명 파일 자체는 `plugins/toolkit/catalog/entries/`에, 분야별 표는 [plugins/toolkit/catalog/README.md](../plugins/toolkit/catalog/README.md)에 있다.

조사 방법은 [RESEARCH.md](../plugins/toolkit/catalog/RESEARCH.md)에 있다. 분야마다 에이전트 하나가 조사해서 쓰고, 다른 에이전트가 출처를 다시 열어 확인했다. 조사한 것은 모두 "조사만 함"이다. 써 본 것이 아니다.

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
