---
id: permission-template
name: 권한 설정 틀
kind: template
categories: [claude-config, security]
verdict: recommended
evidence: official
summary: 커밋은 묻지 않고, 푸시는 묻고, 비밀 파일은 클로드의 읽기 도구로 못 읽게 하는 프로젝트 권한 설정. 완전한 벽은 아니다
start: 푸시할 때 확인 창이 뜨면 내용을 보고 허락한다. 허용 목록까지 터미널에서 넣었다면 커밋은 묻지 않고 한다
install: 세팅 명령(/toolkit:setup)에서 고르면 묻기·금지 규칙은 확인받고 넣고, 허용 목록은 사람이 터미널에서 실행할 명령을 보여 준다. 손으로 할 때는 python3 plugins/toolkit/scripts/merge_settings.py plugins/toolkit/templates/project/permissions-guard.json .claude/settings.json 와 같은 꼴로 permissions-allow.json 을 한 번 더 (없는 규칙만 더한다)
grants: git add, git commit, 새 브랜치 만들기를 확인 창 없이 실행한다. 보통 쓰는 꼴의 푸시는 묻는다(`git -C . push` 같은 꼴은 못 잡는다). 어느 폴더에 있든 .env, .env.*, secrets/ 는 클로드의 파일 읽기 도구와 cat 같은 흔한 명령으로는 읽지 못한다(grep -r 이나 스크립트로는 읽힐 수 있다)
scope: project
sources:
  - https://code.claude.com/docs/en/permissions
  - https://code.claude.com/docs/en/settings
  - https://code.claude.com/docs/en/permission-modes
checked: 2026-12-07
---

## 무엇인가

클로드가 명령을 실행하기 전에 "해도 될까요?" 하고 묻는 확인 창을 프로젝트에 맞게 조절하는 설정 파일이다. 목록 세 개로 되어 있다.

- 묻지 않고 실행: `git add`, `git commit`, 새 브랜치 만들기. 내 컴퓨터 안에서만 바뀌고 되돌리기 쉽다.
- 묻기: `git push`. 저장소 밖으로 나간다. 보통 쓰는 꼴만 잡는다(아래 "조심할 점").
- 읽기 금지: 어느 폴더에 있든 `.env`, `.env.*`, `secrets/`. 비밀번호나 키가 들어 있는 파일이다. 다만 완전히 막히는 것은 아니다(아래 "조심할 점").

자세한 설명과 규칙은 [권한 설정 글](https://github.com/PaKyong/UsefulClaude/blob/main/docs/permissions.md)에 있다.

## 언제 쓰나

새 프로젝트를 시작할 때. 커밋할 때마다 뜨는 확인 창이 번거롭지만, 푸시처럼 밖으로 나가는 일은 계속 확인하고 싶을 때 맞는다.

## 왜 이렇게 판단했나

공식 문서에 있는 기능을 그대로 쓴 것이라 동작이 분명하다. 허용한 것은 되돌리기 쉬운 명령뿐이고, 막는 규칙(묻기, 금지)이 같이 들어 있어서 편해지는 만큼 위험해지지 않는다.

`ls`, `cat`, `git status` 같은 읽기 전용 명령은 넣지 않았다. 공식 문서에 따르면 이런 명령은 규칙이 없어도 원래 묻지 않는다.

## 조심할 점

- **읽기 금지 규칙에는 빈틈이 있다.** 공식 문서에 따르면 이 규칙은 클로드의 파일 읽기 도구와, `cat`·`head`·`tail`·`sed`처럼 클로드가 알아보는 명령에 적용된다. 하지만 그 폴더에서 `grep -r`을 돌리거나 파일을 직접 여는 스크립트를 실행하면 여전히 읽힐 수 있다. 운영체제 수준에서 막으려면 [샌드박스](bash-sandbox.md)를 같이 켠다.
- **푸시 묻기도 빈틈이 있다.** 공식 문서에 따르면 `Bash(git push *)`는 `git -C . push origin main`이나 `git -c ... push` 꼴은 잡지 못하고, 이런 명령 규칙은 "보안 경계가 아니다". 꼭 막아야 하면 GitHub의 브랜치 보호를 같이 쓴다.
- `.env.*` 규칙은 `.env.example`도 막는다. 예시 파일을 읽혀야 하면 그 줄을 좁힌다.
- 허용 목록은 클로드의 권한을 넓히는 것이라 사람이 터미널에서 합치기 스크립트를 실행해 `y`를 쳐서 넣는다. 파일을 통째로 복사하면 기존 설정이 지워지니 복사하지 않는다.
- 틀은 두 파일이다. 묻기·금지(`permissions-guard.json`)는 클로드가 확인받고 넣을 수 있고, 허용(`permissions-allow.json`)은 사람이 넣는다. 합치기 스크립트는 기존 설정을 지우지 않고 없는 규칙만 더한다.
- 자동 모드(클로드가 스스로 판단해 진행하는 방식)에서는 원래 확인 창이 거의 안 떠서, 이 설정의 효과가 잘 드러나지 않는다.

## 비슷한 것

확인 창에서 "다시 묻지 않기"를 고르는 것도 같은 효과를 낸다. 다만 그 규칙은 나만 쓰는 파일(`.claude/settings.local.json`)에 저장되어 다른 프로젝트로 가져갈 수 없다.
