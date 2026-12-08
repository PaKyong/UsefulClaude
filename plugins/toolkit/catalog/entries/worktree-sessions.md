---
id: worktree-sessions
name: 작업 폴더를 나눠 세션 여럿 같이 돌리기
kind: method
categories: [git]
verdict: try
evidence: official
summary: 세션마다 저장소의 복사본 폴더(git worktree)를 따로 줘서 서로 파일을 덮어쓰지 않게 하고, 세션을 뒤에서 돌려 놓고 한 화면에서 살피는 방법
start: `claude --worktree feature-auth`처럼 이름을 붙여 띄우고, 다른 일은 다른 터미널에서 다른 이름으로 또 띄운다
sources:
  - https://code.claude.com/docs/en/worktrees.md
  - https://code.claude.com/docs/en/agent-view.md
  - https://code.claude.com/docs/en/agents.md
  - https://code.claude.com/docs/en/commands.md
  - https://github.com/smtg-ai/claude-squad
checked: 2026-12-04
---

## 무엇인가

클로드 세션 둘이 같은 폴더에서 같은 파일을 고치면 서로 덮어쓴다. 이를 막는 기본 기능이 둘 있다.

**1. 작업 폴더 나누기 (git worktree)**

worktree는 같은 저장소를 다른 폴더에 한 벌 더 펼쳐 놓은 것이다. 브랜치도 따로다.

```bash
claude --worktree feature-auth
```

이렇게 띄우면 `.claude/worktrees/feature-auth/` 폴더와 `worktree-feature-auth` 브랜치가 생기고 클로드가 그 안에서 일한다. 다른 터미널에서 다른 이름으로 또 띄우면 두 세션이 따로 논다. 끝낼 때 바뀐 것이 없으면 폴더를 알아서 지우고, 있으면 남길지 묻는다.

서브에이전트도 역할 파일에 `isolation: worktree`를 적으면 자기 폴더를 받는다.

**2. 뒤에서 돌리기와 한 화면에서 보기 (agent view)**

```bash
claude --bg "불안정한 테스트 원인을 찾아라"
claude --agent code-reviewer --bg "PR 1234의 검토 의견을 처리해라"
claude agents
```

`--bg`는 세션을 뒤에서 돌린다. `--agent`를 붙이면 [역할 파일](role-subagents.md)로 띄운다. `claude agents`는 돌고 있는 세션을 한 화면에 모아 보여 주고, 어느 것이 사람 답을 기다리는지 알려 준다. 뒤에서 도는 세션은 코드를 고치기 전에 자기 worktree로 옮겨 간다. 터미널을 닫거나 컴퓨터가 잠들어도 세션은 남는다. 컴퓨터를 끄면 멈춘다.

## 언제 쓰나

서로 상관없는 일 두세 개를 동시에 시키고 싶을 때. 예: 한 세션은 기능을 만들고 다른 세션은 버그를 고친다.

## 왜 이렇게 판단했나

**써 볼 만함.** 반은 지금 써도 되고 반은 아직 이르다. worktree로 띄우는 쪽부터 써 본다.

- worktree로 띄우는 쪽은 실험 딱지가 없고 문서가 자세하다. 지금 써도 된다.
- 한 화면에서 보는 쪽(agent view)은 공식 문서가 "연구용 미리보기"라고 적는다. 화면과 단축키가 바뀔 수 있다.
- 이 기본 기능들을 써 본 사람의 평은 따로 찾지 못했다. 근거는 공식 문서뿐이다.

## 조심할 점

- **새 폴더에는 설치한 것이 없다.** worktree는 git이 관리하는 파일만 가져온다. 의존성은 다시 깔아야 하고, `.env`처럼 git에 안 올리는 파일은 없다. 프로젝트 최상위에 `.worktreeinclude` 파일을 두고 `.env`를 적으면 새 폴더로 복사해 준다.
- `.claude/worktrees/`를 `.gitignore`에 넣는다. 안 넣으면 본래 폴더에서 추적 안 된 파일로 보인다.
- 끝낼 때 "지우기"를 고르면 그 폴더와 브랜치의 작업이 모두 사라진다. git에 안 올리는 파일은 바뀐 것으로 세지 않으니 필요하면 먼저 꺼내 둔다.
- 새 worktree는 원격 저장소의 기본 브랜치에서 갈라진다. 지금 하던 브랜치에서 가르려면 설정 `worktree.baseRef`를 `"head"`로 둔다.
- 세션마다 사용량이 따로 나간다. 셋을 돌리면 세 배다.
- 권한 허락("다시 묻지 않기")은 본래 폴더의 설정에 저장돼서 모든 worktree에 같이 적용된다.

## 비슷한 것

- 기본 명령 `/batch`: 큰 변경을 5~30조각으로 나눠 조각마다 worktree를 받은 일꾼을 붙인다.
- claude-squad: tmux(터미널 나누기 프로그램)와 worktree로 같은 일을 하는 바깥 도구. 별 약 8,900개, 2026년 11월에도 고쳐졌다. 위 기본 기능과 겹쳐서 따로 올리지 않았다. Codex 같은 다른 AI 도구를 같이 쓸 때는 쓸모가 있다.
- [에이전트 팀](agent-teams.md): 세션끼리 일을 나누고 이야기까지 해야 할 때.
