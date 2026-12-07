# UsefulClaude

클로드 코드(Claude Code)를 잘 쓰는 도구와 방법을 찾아 모으고, 분야별로 골라 추천하는 저장소다. 도구는 플러그인, 스킬, MCP 도구(클로드에 붙이는 외부 기능) 등이고, 방법은 작업 방식이나 팀 구성 방식이다. 추천마다 출처와 확인한 날짜가 붙어 있다.

- 분야별 추천 표: [plugins/toolkit/catalog/README.md](plugins/toolkit/catalog/README.md)
- 정리 글: [docs/](docs/)

이 저장소는 플러그인 `toolkit`으로도 쓸 수 있다. 새 프로젝트에서 `/toolkit:setup` 한 줄을 치면, 프로젝트 종류를 고르고 그에 맞는 추천을 받아 고른 것을 처리한다. 어떤 도구가 쓸 만한지 궁금하면 `/toolkit:ask`로 묻는다.

## 처음 한 번 설치

터미널에서 사람이 직접 실행한다.

```bash
claude plugin marketplace add PaKyong/UsefulClaude
```

```bash
claude plugin install toolkit@usefulclaude
```

첫 줄은 이 저장소를 "플러그인을 받아 오는 곳"(마켓플레이스)으로 등록하고, 둘째 줄은 거기서 `toolkit`을 깐다. 깐 뒤에는 클로드를 다시 띄운다.

## 새 프로젝트에서 쓰기

그 프로젝트 폴더에서 클로드를 띄우고 이렇게 친다.

```
/toolkit:setup
```

1. 프로젝트 종류(웹 서비스, 데이터 분석 등)를 고른다. 안 골라도 된다.
2. 고른 분야와 공통 분야(코드 품질, git, 보안 등)의 추천이 번호를 달고 나온다.
3. 쓸 번호를 고르면, 막기만 하는 설정(비밀 파일 읽기 금지 등)은 확인받고 넣어 준다. 클로드의 권한이 넓어지는 것(플러그인 설치, MCP 연결, 허용 목록)은 명령만 모아서 보여 주고, 사람이 실행한다.
4. 고른 것과 고르지 않은 것을 `.claude/toolkit-setup.json`에 적어 둔다. 다음에 다시 실행하면 새로 올라온 것과 추천으로 바뀐 것만 묻는다. 지난번에 고르거나 거절한 것까지 전부 다시 보고 싶으면 `/toolkit:setup 전부`라고 친다.

## 궁금한 것 물어보기

어느 프로젝트에서든 이렇게 묻는다.

```
/toolkit:ask superpowers 쓸 만해?
```

```
/toolkit:ask 클로드로 문서 작업을 자동화하려면 뭐가 좋아?
```

- 이름이나 링크를 물으면 목록에서 그 설명 파일을 찾아 답한다. 하고 싶은 일을 물으면 맞는 분야의 목록에서 골라 답한다.
- 답에는 무엇이고 어떻게 동작하는지, 권하는지와 그 이유, 까는 법, 출처 링크와 확인한 날이 들어간다. 깔지는 않는다. 까는 명령은 사람이 실행한다.
- 목록에 없으면 조사해서 답하고, 조사한 것을 초안으로 남긴다. 초안은 `~/.claude/plugins/data/toolkit-usefulclaude/drafts/`에 쌓인다. 물어본 프로젝트에는 아무것도 쓰지 않는다.
- 이 저장소 폴더에서 `/toolkit:ask`를 치면 쌓인 초안을 보여 준다. 고른 초안은 다른 에이전트가 출처와 까는 법을 다시 확인한 뒤 목록(`entries/`)에 들어간다. 커밋은 사람이 정한다.
- 명령을 치지 않고 "○○ 플러그인 쓸 만해?"라고만 물어도 클로드가 이 명령을 알아서 부를 수 있다. 그때는 목록에서만 답하고, 웹에서 조사하기 전에 한 번 묻는다.

## 업데이트

공식 목록이 아닌 마켓플레이스는 자동 업데이트가 기본으로 꺼져 있다. 직접 받으려면:

```bash
claude plugin marketplace update usefulclaude
```

```bash
claude plugin update toolkit@usefulclaude
```

그다음 클로드 세션 안에서 `/reload-plugins`를 치거나 클로드를 다시 띄운다. 자동 업데이트를 켜려면 세션 안에서 `/plugin` → Marketplaces 탭 → `usefulclaude`를 골라 켠다.

`plugin.json`에 판 번호(`version`)를 적지 않아서, 이 저장소에 커밋이 올라올 때마다 새 판으로 잡힌다.

## 고치면서 시험해 보기

설치하지 않고 그 세션에만 불러온다.

```bash
claude --plugin-dir ./plugins/toolkit
```

## 이 저장소에서 조사 돌리기

이 저장소를 고치는 사람용이다. 플러그인을 깔아도 이 명령은 따라가지 않는다(이 저장소의 `.claude/skills/research/`에만 있다).

```
/research
```

- 지난번 조사 뒤로 새로 나오거나 바뀐 것을 찾는다. 정해진 세 곳(공식 플러그인 목록, 커뮤니티 플러그인 목록, 클로드 코드 바뀐 기록)은 스크립트(`plugins/toolkit/scripts/research.py`)가 GitHub에서 지난번 판과 지금 판을 받아 비교한다. 그 밖에는 웹 검색으로 찾는다.
- 한 번에 새 설명 파일 5개, 고치는 설명 파일 5개까지 넣거나 고친다. 같은 일을 하는 것은 약한 쪽을 뺀다(써 본 기록이 있는 것은 빼지 않고 제안만 한다). 넣기 전에 다른 에이전트가 출처와 까는 법을 다시 확인한다.
- 결과는 `research/<날짜>` 브랜치의 커밋 하나와 보고서 `reports/research-<날짜>.md`로 남는다. main에는 넣지 않고 푸시도 하지 않는다. 사람이 보고서와 바뀐 파일을 읽고 main에 합친다.
- 합치지 않은 조사 브랜치가 남아 있으면 다음 조사는 돌지 않는다. main에서, 커밋 안 한 것이 없을 때만 돈다.
- 어디까지 봤는지는 `reports/research-state.json`(기준 파일)에 적는다. 한 번에 다 보여 주지 못한 새 플러그인과 바뀐 기록은 다음 조사가 이어서 본다.
- 확인 창 없이 도는 명령은 읽기만 하는 스크립트뿐이다: `research.py`의 `scan`, `changelog`, `plugins`, `changes`와 `ask.py find`. 기준 파일을 쓰는 `research.py record`와 커밋은 평소 권한 설정대로다.

## 깔면 생기는 것

- 명령(스킬) 둘: `/toolkit:setup`과 `/toolkit:ask`. 세팅 명령은 사용자가 칠 때만 돈다. 물어보기 명령은 클로드 코드 도구에 대한 질문이면 클로드가 알아서 부를 수 있다(그때는 목록에서만 답하고, 조사 전에 묻는다).
- 자동으로 도는 규칙(훅)과 MCP 연결은 없다.
- 확인 창 없이 도는 명령은 읽기만 하는 스크립트뿐이다(스킬의 `allowed-tools`에 적었다): 세팅 명령의 `setup.py recommend`, 물어보기 명령의 `ask.py`의 `find`, `list`, `check-draft`, `drafts`. `setup.py recommend`는 설치 여부를 보려고 `claude plugin list --json`(읽기만 하는 명령)도 부른다. 파일을 쓰는 일(초안 쓰기, 목록에 넣기, 설정 바꾸기)은 평소 권한 설정대로 확인 창이 뜬다.

## 한계

- `python3`가 있어야 한다. 윈도우는 다루지 않는다.
- "설치됨" 표시는 `claude plugin install`로 깐 플러그인만 알아본다. `claude mcp add`나 npm으로 깐 것은 설치 여부를 모르는 것으로 나온다.
- 플러그인을 지우면(마지막으로 깔려 있던 곳에서 지우면) 초안 폴더도 같이 지워진다. 남기고 싶은 초안은 그 전에 이 저장소에서 목록에 넣는다.
- 고치면서 시험할 때(`--plugin-dir`)는 플러그인 id가 `toolkit@inline`이라, 초안이 깐 플러그인과 다른 폴더(`~/.claude/plugins/data/toolkit-inline/drafts/`)에 쌓인다.
- 조사 명령은 GitHub API를 로그인 없이 쓴다. 한 시간에 60번까지라, 짧은 사이에 여러 번 돌리면 막힐 수 있다(한 번 도는 데 서너 번 쓴다).
- 허용 목록을 넣는 스크립트는 터미널에서 사람이 `y`를 쳐야 쓴다. 이 검사는 실수를 막는 장치일 뿐 벽은 아니다. 클로드가 허용 목록을 넣지 못하게 하는 진짜 장치는 세팅 명령의 규칙과 클로드 코드의 확인 창이다.

## 근거

- [플러그인 찾기와 설치 공식 문서](https://code.claude.com/docs/en/discover-plugins): 자동 업데이트 기본값과 켜는 곳, `/reload-plugins` (2026-12-07 확인)
- [마켓플레이스 공식 문서](https://code.claude.com/docs/en/plugin-marketplaces) (2026-12-07 확인)
- [플러그인 불러오기 공식 문서](https://code.claude.com/docs/en/plugins/loading): `version`을 적지 않으면 커밋으로 판을 정한다는 것 (2026-12-07 확인)
- [플러그인 참고 공식 문서](https://code.claude.com/docs/en/plugins-reference): 초안을 두는 플러그인 데이터 폴더(`${CLAUDE_PLUGIN_DATA}`)의 위치와 이름 짓는 법, 업데이트 뒤에도 남고 플러그인을 지우면 같이 지워진다는 것 (2026-12-07 확인)
- [스킬 공식 문서](https://code.claude.com/docs/en/skills): `disable-model-invocation`을 적지 않으면 클로드가 알아서 부를 수 있다는 것, `allowed-tools` (2026-12-07 확인)
- `claude plugin --help`, `claude plugin marketplace --help`, `claude plugin update --help`, `claude --plugin-dir ./plugins/toolkit plugin details toolkit`(id가 `toolkit@inline`으로 나옴) (2026-12-07, 이 컴퓨터에서 확인)
