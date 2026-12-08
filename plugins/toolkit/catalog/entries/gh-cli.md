---
id: gh-cli
name: GitHub 일은 gh 명령으로 시키기
kind: method
categories: [git]
verdict: recommended
evidence: official
summary: GitHub의 명령줄 도구(gh)를 깔고 로그인해 두면, 따로 연결 설정 없이 클로드가 변경 요청(PR)을 열고 검토 의견과 이슈를 읽는다. GitHub MCP 연결과의 차이도 정리
start: `gh`를 깔고 터미널에서 `gh auth login`으로 한 번 로그인해 둔 뒤, 클로드에게 "이 브랜치로 PR 열어 줘"처럼 시킨다
sources:
  - https://code.claude.com/docs/en/best-practices.md
  - https://code.claude.com/docs/en/github-actions.md
  - https://code.claude.com/docs/en/ship-command.md
  - https://code.claude.com/docs/en/commands.md
  - https://code.claude.com/docs/en/mcp.md
  - https://github.com/anthropics/claude-plugins-official/tree/main/external_plugins/github
  - https://openrouter.ai/blog/insights/mcp-vs-cli-vs-skills
  - https://www.checklyhq.com/blog/mcp-vs-cli-token-efficiency/
checked: 2026-12-07
---

## 무엇인가

클로드에게 GitHub 일(변경 요청(PR) 열기, 검토 의견 읽기, 이슈 보기)을 시키는 길은 둘이다.

1. **명령줄 도구 `gh`(GitHub CLI)**: 내 컴퓨터에 깔고 `gh auth login`으로 한 번 로그인해 둔다. 클로드는 셸 명령으로 `gh`를 부른다.
2. **GitHub MCP 연결**: 클로드에 GitHub 서버를 도구로 붙인다. 공식 플러그인 목록의 `github` 플러그인이 이것이다. GitHub에서 개인 접근 토큰을 만들어 환경 변수(`GITHUB_PERSONAL_ACCESS_TOKEN`)에 넣어야 한다.

먼저 1번으로 시작하면 된다. 공식 문서가 이렇게 적는다: 바깥 시스템에 명령줄 도구가 있으면 대개 그쪽이 가장 쉬운 길이고, `gh`가 깔려 있고 로그인돼 있으면 클로드는 따로 설명해 주지 않아도 PR을 열고 검토 의견을 읽는다.

기본 기능 여럿도 `gh`가 있어야 돈다.

| 기본 기능 | `gh`가 하는 일 |
|---|---|
| `/install-github-app` | 설치의 첫 단계가 `gh` 로그인이다 |
| [`/ship`, `/steward`](ship-command.md) | `gh` 2.63 이상이 있어야 PR을 지켜본다 |
| `/autofix-pr` | 지금 브랜치의 PR을 `gh`로 찾는다 |
| `/web-setup` | 내 `gh` 로그인을 클라우드 세션에 넘긴다 |

## 언제 쓰나

GitHub에 저장소가 있으면 언제나. 예: "이 브랜치로 PR 열어 줘", "123번 PR의 검토 의견을 읽고 고쳐 줘", "열려 있는 이슈 중 버그만 추려 줘".

## 왜 이렇게 판단했나

**추천.** 공식 문서가 권하는 길이고, 한 번 깔고 로그인하면 끝이다.

- 공식 문서(잘 쓰는 법)가 `gh`를 예로 들어 명령줄 도구 쪽을 먼저 권한다. 위 표의 기본 기능들도 `gh`에 기대고 있다.
- MCP 쪽은 토큰을 만들어 넣는 일이 더 든다.
- "MCP는 클로드가 읽는 글을 많이 잡아먹는다"는 말은 지금은 반만 맞다. 직접 재 본 글 둘이 엇갈린다.
  - OpenRouter(2026-11-11, 모델 사용권을 파는 곳)는 GitHub 일 하나를 모델 넷으로 세 번씩 돌려 쟀다. Sonnet 5.5에서 `gh`는 입력 1,421토큰, GitHub MCP(기본 도구 46개)는 59,417토큰이었다. 다만 도구를 필요할 때만 불러오는 기능(tool search)을 켜면 Claude 모델에서는 도구 46개의 처음 부담이 600토큰 아래로 줄었다고 같이 적었다. 모델마다 결과가 달라서, Haiku 5.5는 그렇게 했을 때 전체 입력이 오히려 늘었다(154,623 대 99,319토큰).
  - Checkly의 Stefan Judis(2026-07-30)는 클로드 코드가 이제 MCP 도구의 이름만 먼저 싣고 설명은 쓸 때 불러오므로 차이가 거의 없어졌다고 썼다. 다만 그가 직접 잰 것은 GitHub가 아니라 브라우저 도구(Playwright)다.
  - 클로드 코드 공식 문서도 tool search가 기본으로 켜져 있고 세션을 시작할 때는 도구 이름과 서버 안내문만 싣는다고 적는다.
- 그래서 `gh`를 권하는 까닭은 토큰보다는 "설정이 없고 기본 기능이 이미 쓴다"는 쪽이다. 두 글 모두 클로드 코드 안에서 `gh`와 GitHub MCP를 나란히 놓고 잰 것은 아니다. 그런 비교는 찾지 못했다.

## 조심할 점

- **클로드가 내 이름으로 움직인다.** `gh` 로그인을 그대로 쓰므로 클로드가 올린 PR과 댓글은 내가 한 것으로 남는다. 내 계정이 할 수 있는 일은 클로드도 할 수 있다.
- `gh` 명령도 셸 명령이라 권한 규칙이 그대로 걸린다. 규칙은 `Bash(git push *)` 같은 꼴로 적는다. `/ship` 문서가 이것을 푸시를 아예 막는 규칙의 예로 든다.
- `/install-github-app`은 github.com 저장소에서만 된다. GitLab이나 Bitbucket이면 안내만 띄우고 끝난다.
- 버전을 본다. `gh`가 2.63보다 낮으면 `/ship`의 지켜보기가 시작되지 않는다.

## 비슷한 것

- GitHub MCP 연결(`github` 플러그인): 셸 명령을 쓸 수 없는 곳에서 쓸 만하다. OpenRouter 글의 결론도 "명령줄 도구가 있으면 그쪽, 없거나 MCP의 로그인 방식이 필요하면 MCP"다.
- [GitHub에서 @claude 부르기](claude-github-action.md): 내 컴퓨터가 아니라 GitHub 서버에서 클로드를 돌리는 방법.
- [이슈 관리 도구 잇기](issue-tracker-mcp.md): Linear나 Jira처럼 `gh`로 못 닿는 곳.
