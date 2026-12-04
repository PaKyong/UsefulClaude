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
