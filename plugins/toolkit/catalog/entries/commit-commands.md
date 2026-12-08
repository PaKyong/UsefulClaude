---
id: commit-commands
name: commit-commands (커밋·PR 만들기 명령 묶음)
kind: plugin
categories: [git]
verdict: rejected
evidence: official
tried: 조사만 함
summary: 커밋 하나 만들기(/commit), 커밋·푸시·변경 요청(PR) 열기를 한 번에 하기(/commit-push-pr), 지워진 브랜치 치우기(/clean_gone) 명령 셋을 더하는 Anthropic 공식 플러그인
install: claude plugin install commit-commands@claude-plugins-official
grants: 명령 셋이 생긴다(/commit, /commit-push-pr, /clean_gone). 자동 실행 규칙(훅)과 바깥 연결은 없고 부를 때만 동작한다. 명령이 도는 동안에는 git add·commit·push와 gh pr create를 묻지 않고 실행하도록 미리 허락돼 있다
scope: user
sources:
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/commit-commands
  - https://code.claude.com/docs/en/quickstart.md
  - https://code.claude.com/docs/en/best-practices.md
  - https://code.claude.com/docs/en/ship-command.md
  - https://code.claude.com/docs/en/commands.md
  - https://code.claude.com/docs/en/github-actions.md
  - https://raw.githubusercontent.com/anthropics/claude-plugins-community/main/.claude-plugin/marketplace.json
checked: 2026-12-07
---

## 무엇인가

git에서 자주 하는 일 셋을 명령으로 묶은 플러그인이다. Anthropic이 만들었고 버전은 1.0.1이다. 안에 든 것은 명령 파일 셋뿐이다.

- `/commit`: 바뀐 내용과 최근 커밋 10개를 보고 커밋 하나를 만든다.
- `/commit-push-pr`: `main` 브랜치에 있으면 새 브랜치를 만들고, 커밋하고, 푸시하고, `gh pr create`로 변경 요청(PR)을 연다. 이 모두를 한 번에 한다.
- `/clean_gone`: 원격 저장소에서 이미 지워진 브랜치를 내 컴퓨터에서도 지운다. 그 브랜치에 딸린 작업 폴더(worktree)도 같이 지운다.

명령 파일 맨 위에 "이 명령이 도는 동안 허락 없이 써도 되는 명령"이 적혀 있다. 그래서 `/commit`은 묻지 않고 커밋까지, `/commit-push-pr`은 묻지 않고 푸시와 PR 열기까지 간다.

## 언제 쓰나

커밋이나 PR 열기를 대화 없이 한 번에 끝내고 싶을 때 쓰라고 만든 것이다. 다만 아래 이유로 권하지 않는다.

## 왜 이렇게 판단했나

**비추천.** 나쁜 플러그인이 아니라, 기본 기능으로 같은 일이 된다.

- **말로 시키면 된다.** 이것이 가장 큰 이유다. 공식 시작 안내가 "바뀐 것을 알맞은 설명과 함께 커밋해 줘"라고 그냥 말하라고 가르친다. 브랜치 만들기, 충돌 풀기도 같은 식이다. PR도 마찬가지다. 공식 문서(잘 쓰는 법)는 `gh`가 깔려 있고 로그인돼 있으면 클로드가 따로 설명해 주지 않아도 PR을 연다고 적는다.
- **PR까지 한 번에 가는 기본 명령 [`/ship`](ship-command.md)도 있다.** v2.1.330부터 커밋, 푸시, PR 열기를 하고 검토와 뒤처리까지 이어 준다. 다만 `/commit-push-pr`을 다 대신하지는 못한다. 공개 저장소에서는 커밋 안 한 변경을 커밋해 주지 않고, 포크나 GitHub Enterprise에서는 PR을 직접 열어야 한다. 그런 곳에서는 `/ship` 전에 커밋이나 PR 열기를 따로 해야 한다(말로 시켜도 된다).
- 그래서 이 플러그인에 남는 것은 "묻지 않고 한 번에"라는 편의와 `/clean_gone` 하나다. 이것 때문에 플러그인을 하나 더 둘 까닭은 약하다고 봤다. 비추천은 그대로 둔다.
- 이 플러그인을 써 보고 평한 글은 찾지 못했다. 찾은 것은 플러그인 소개를 옮긴 목록 글들이다.

같은 커밋·PR 흐름을 하루에도 여러 번, 확인 없이 돌리고 싶은 사람에게는 쓸모가 있을 수 있다.

## 조심할 점

- **`/clean_gone`은 강제로 지운다.** 브랜치는 `git branch -D`로, 작업 폴더는 `--force`로 지운다. 원격에서는 지워졌지만 내 컴퓨터에만 남아 있던 커밋이 있으면 같이 사라진다.
- **`/commit-push-pr`은 중간에 확인하지 않는다.** 명령 파일이 "한 번에 다 하라"고 시킨다. 무엇이 올라가는지 보려면 먼저 `git status`를 본다.
- 플러그인의 소개 글(README)은 "비밀 파일(.env 등)은 커밋하지 않는다", "커밋 글이 저장소의 말투를 따른다"고 적는다. 그런데 명령 파일 안에는 비밀 파일에 대한 지시가 없다. 클로드의 기본 동작에 기대는 것으로 보이지만 확인하지 못함.
- `/commit-push-pr`은 GitHub 명령줄 도구 `gh`가 깔려 있어야 한다([gh 명령으로 시키기](gh-cli.md)).

## 비슷한 것

- 기본 명령 [`/ship`과 `/steward`](ship-command.md): 위에 적은 대로 더 넓게 겹친다.
- [체크포인트와 되감기](checkpoint-rewind.md): 커밋하기 전의 실수는 이쪽으로 되돌린다.
- 커뮤니티 플러그인 목록에도 커밋 글을 써 주는 플러그인이 여럿 있다(예: commit-plugin). 같은 이유로 따로 올리지 않았다.
