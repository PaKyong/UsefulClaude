---
id: team-shared-config
name: 클로드 설정을 저장소에 올려 팀과 같이 쓰기
kind: method
categories: [git]
verdict: recommended
evidence: official
summary: 프로젝트 안내문(CLAUDE.md), 팀 설정, MCP 연결, 스킬을 git에 커밋해서 저장소를 받는 사람 모두가 같은 클로드 설정으로 일하게 하고, 개인 설정은 따로 빼 두는 방법
start: 누가 일하든 필요한 빌드·테스트 명령과 코드 규칙은 `CLAUDE.md`에, 팀 권한 규칙은 `.claude/settings.json`에 적어 커밋한다. 개인 취향은 `CLAUDE.local.md`에 둔다
sources:
  - https://code.claude.com/docs/en/settings.md
  - https://code.claude.com/docs/en/memory.md
  - https://code.claude.com/docs/en/mcp.md
  - https://code.claude.com/docs/en/best-practices.md
  - https://code.claude.com/docs/en/commands.md
  - https://dev.to/myougatheaxo/standardizing-claude-code-across-your-team-claudemd-hooks-and-shared-skills-2nbn
checked: 2026-12-07
---

## 무엇인가

클로드의 설정 파일은 "git에 올려 팀이 같이 쓰는 것"과 "나만 쓰는 것"으로 자리가 나뉘어 있다. 올릴 것을 올려 두면, 저장소를 받은 사람은 따로 맞추지 않아도 같은 규칙으로 클로드를 쓴다. 기본 기능이라 깔 것이 없다.

| 무엇 | 팀과 같이 쓰는 자리 (커밋한다) | 나만 쓰는 자리 (커밋하지 않는다) |
|---|---|---|
| 안내문 | `CLAUDE.md` 또는 `.claude/CLAUDE.md` | `CLAUDE.local.md` |
| 설정(권한, 훅, 플러그인) | `.claude/settings.json` | `.claude/settings.local.json` |
| MCP 연결 | 프로젝트 최상위의 `.mcp.json` | 내 컴퓨터의 `~/.claude.json` |
| 팀의 일하는 절차 | `.claude/skills/이름/SKILL.md` | `~/.claude/skills/` |

- 안내문에는 누가 일하든 똑같이 필요한 것을 적는다: 빌드와 테스트 명령, 코드 규칙, 구조에 대한 결정. 개인 취향은 `CLAUDE.local.md`에 둔다.
- 같은 설정이 여러 곳에 있으면 "내 프로젝트 설정 > 팀 설정 > 내 전체 설정" 순서로 이긴다. 그래서 팀 설정이 마음에 안 드는 사람은 커밋 없이 자기 `.claude/settings.local.json`에서 바꿀 수 있다. 허용 목록 같은 목록은 덮어쓰지 않고 합쳐진다.
- MCP 연결은 `claude mcp add --scope project ...`로 더하면 `.mcp.json`에 적힌다.

## 언제 쓰나

둘 이상이 한 저장소에서 클로드를 쓸 때. 혼자여도 컴퓨터가 여러 대거나 클라우드 세션을 쓰면 같은 효과가 있다(클라우드 세션은 저장소를 새로 받아서 시작하므로 내 컴퓨터의 개인 설정은 보지 못한다. 예외는 아래 "조심할 점"에 있다).

예: 팀 설정에 "테스트 명령은 묻지 않고 실행, `.env` 읽기는 금지"를 적어 커밋하면 모두에게 같은 규칙이 걸린다.

## 왜 이렇게 판단했나

**추천.** 공식 문서 세 곳(설정, 기억, MCP)이 같은 방식을 설명하고, 파일을 커밋하는 것 말고는 드는 것이 없다.

- 설정 문서에 "팀과 설정 나누기" 절이 따로 있고, 기억 문서의 표는 프로젝트 안내문을 "버전 관리로 팀과 나누는 것"으로 적는다. MCP 문서도 `.mcp.json`을 커밋하라고 적는다.
- 잘 쓰는 법 문서는 팀의 절차(배포 순서, 장애 대응 순서 같은 것)를 스킬 파일로 저장소에 두라고 권한다.
- 실제 팀에 적용해 본 사람의 글은 찾지 못했다. 찾은 글은 방법을 설명한 글이고, 그중 하나(dev.to의 myougaTheAxo)는 유료 묶음을 파는 글이라 근거로 무겁게 보지 않았다. 판단의 근거는 공식 문서다.

## 조심할 점

- **커밋한 훅은 남의 컴퓨터에서도 돈다.** 팀 설정의 훅(자동 실행 규칙)과 권한은 그 저장소에서 일하는 모두에게 적용된다. 이 파일들을 고치는 변경은 코드처럼 검토한다.
- **허용 규칙은 바로 안 먹는다.** 받은 사람이 그 폴더를 "믿는다"고 한 뒤에야 허용 규칙, 환경 변수, 플러그인 목록 위치가 적용된다. 금지 규칙과 "물어보기" 규칙은 바로 적용된다.
- **저장소 파일로는 못 정하는 값이 있다.** 예를 들어 권한 방식을 자동(`auto`)이나 모두 허용(`bypassPermissions`)으로 두는 것은 팀 설정에 적어도 듣지 않는다.
- **`.mcp.json`의 연결은 처음에 쓸지 묻는다.** 다만 화면 없이 도는 실행(`claude -p`)과 클라우드 세션은 물을 수가 없어서 묻지 않고 싣는다.
- **클라우드 세션은 커밋한 설정을 다 읽지는 않는다.** 저장소 하나로 여는 보통 세션은 팀 설정을 읽는다. 하지만 프로젝트(Projects) 안의 스레드에서는 저장소의 권한 규칙, 훅, 환경 변수가 적용되지 않는다. 저장소 여러 개로 여는 세션은 플러그인에 관한 항목 둘만 읽는다.
- `.claude/settings.local.json`은 클로드가 만들 때 git이 무시하도록 알아서 해 둔다. 손으로 만들었다면 `.gitignore`에 직접 넣는다. `CLAUDE.local.md`도 직접 넣는다.
- 안내문은 파일 하나에 200줄 아래를 권한다. 길수록 클로드가 덜 따른다.

## 비슷한 것

- 목록의 [권한 설정 틀](permission-template.md): 팀 설정 파일에 넣을 권한 규칙의 본보기.
- 목록의 [역할별 서브에이전트](role-subagents.md): 역할 파일(`.claude/agents/`)도 같은 방식으로 커밋해서 나눈다.
- 기본 명령 `/team-onboarding`: 내 최근 30일 사용 기록으로 새 팀원용 안내 글을 만들어 준다.
- `AGENTS.md`: 다른 AI 도구와 같이 쓰는 안내문. 작업 폴더와 그 위 폴더에 `CLAUDE.md`도 `CLAUDE.local.md`도 없을 때만 클로드가 이것을 읽는다(v2.1.277부터). 개인용 `CLAUDE.local.md` 하나만 있어도 읽지 않는다.
- 조직 전체에 강제해야 하는 규칙은 관리자 설정(managed settings)으로 내린다. 개인이나 팀 파일로는 못 덮는다.
