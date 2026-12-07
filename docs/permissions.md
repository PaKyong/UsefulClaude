# 권한 설정

## 한 줄 요약

자주 쓰고 되돌리기 쉬운 명령은 미리 허용해 두고, 밖으로 나가는 명령은 묻게 하고, 비밀 파일은 클로드의 읽기 도구와 흔한 명령으로는 못 읽게 막는다. 확인 창은 줄어든다. 다만 이 규칙은 클로드가 보통 쓰는 명령 꼴에 맞춘 것이라 완전한 벽은 아니다. 빈틈은 샌드박스로 막는다(아래 "알아 둘 규칙").

## 하는 법

프로젝트 하나에만 적용하는 설정이다. 그 프로젝트의 `.claude/settings.json`에 둔다. 틀은 두 파일로 나뉘어 있다.

- [permissions-guard.json](../plugins/toolkit/templates/project/permissions-guard.json): 묻기(`ask`)와 금지(`deny`). 막기만 하므로 클로드에게 맡겨도 된다.
- [permissions-allow.json](../plugins/toolkit/templates/project/permissions-allow.json): 허용(`allow`). 클로드의 권한이 넓어지므로 사람이 직접 넣는다.

넣을 때는 합치기 스크립트를 쓴다. 이미 있는 설정은 그대로 두고 없는 규칙만 더한다. 설정 파일이 아직 없어도 같은 명령을 쓴다. 이 저장소에서 실행할 때의 꼴:

```bash
python3 plugins/toolkit/scripts/merge_settings.py plugins/toolkit/templates/project/permissions-guard.json .claude/settings.json
```

```bash
python3 plugins/toolkit/scripts/merge_settings.py plugins/toolkit/templates/project/permissions-allow.json .claude/settings.json
```

스크립트는 더할 규칙을 먼저 보여 주고 `y`를 쳐야 쓴다. 둘째 명령(허용 목록)은 터미널에서 사람이 직접 실행할 때만 쓴다. 다만 이 검사는 실수를 막는 장치일 뿐 벽은 아니다. 클로드가 허용 목록을 넣지 못하게 하는 진짜 장치는 세팅 명령의 규칙과 클로드 코드의 확인 창이다. 다른 프로젝트에서 플러그인으로 쓸 때는 `/toolkit:setup`이 실제 경로를 넣은 명령을 보여 준다.

두 틀을 합치면 목록 세 개가 된다.

```json
{
  "permissions": {
    "allow": ["Bash(git add *)", "Bash(git commit *)", "Bash(git switch -c *)", "Bash(git checkout -b *)"],
    "ask":   ["Bash(git push *)"],
    "deny":  ["Read(**/.env)", "Read(**/.env.*)", "Read(**/secrets/**)"]
  }
}
```

| 목록 | 뜻 | 여기 넣은 것 | 이유 |
|---|---|---|---|
| `allow` | 묻지 않고 실행 | 커밋, 새 브랜치 만들기 | 내 컴퓨터 안에서만 바뀌고 되돌리기 쉽다 |
| `ask` | 물어봄 | 푸시 | 저장소 밖(GitHub)으로 나간다 (보통 쓰는 꼴만 잡는다. 아래 규칙 참고) |
| `deny` | 못 하게 막음 | 어느 폴더에 있든 `.env`, `.env.*`, `secrets/` 읽기 | 비밀번호나 키가 들어 있는 파일 (빈틈은 아래 규칙 참고) |

알아 둘 규칙:

- **겹치면 막는 쪽이 이긴다.** 순서는 `deny` → `ask` → `allow`다. 예를 들어 `allow`에 `Bash(git *)`가 있어도 `ask`에 `Bash(git push *)`가 있으면 푸시는 물어본다.
- **`*` 앞의 빈칸에 뜻이 있다.** `Bash(ls *)`는 `ls`, `ls -la`에만 맞고, `Bash(ls*)`는 `lsof`에도 맞는다.
- **이어 붙인 명령은 조각마다 따로 본다.** `git add . && git push`는 `git add`가 허용돼 있어도 `git push` 때문에 물어본다.
- **읽기만 하는 명령은 넣을 필요가 없다.** `ls`, `cat`, `grep`, `find`, `git status` 같은 것은 규칙이 없어도 원래 묻지 않는다.
- **여러 설정 파일의 목록은 합쳐진다.** `~/.claude/settings.json`에 적은 허용 목록과 프로젝트의 허용 목록이 둘 다 적용된다.
- **읽기 금지(`deny`의 `Read(...)`)는 완전한 벽이 아니다.** 클로드의 파일 읽기 도구와 `cat`, `head`, `tail`, `sed`처럼 클로드가 알아보는 명령은 막는다. 하지만 그 폴더에서 `grep -r`을 돌리거나 파일을 직접 여는 스크립트를 실행하면 읽힐 수 있다. 운영체제 수준에서 막으려면 샌드박스(`/sandbox`)를 같이 켠다.
- **명령 규칙은 보통 쓰는 꼴만 잡는다.** 공식 문서의 예로, `Bash(git push *)`는 `git push origin main`은 잡지만 `git -C . push origin main`이나 `git -c push.default=current push origin main`은 잡지 못한다. 공식 문서도 이런 규칙은 "보안 경계가 아니다"라고 적는다. 푸시를 꼭 막아야 한다면 GitHub 쪽 보호 규칙(브랜치 보호)을 같이 쓴다.
- **`**/`를 붙여야 하위 폴더까지 막는다.** `Read(./.env)`는 지금 폴더의 `.env`에 맞춘 규칙이다. `packages/api/.env`처럼 깊이 있는 파일까지 막으려고 틀은 `Read(**/.env)` 꼴로 적었다. `.env.*`는 `.env.example`까지 막으니, 예시 파일을 읽혀야 하면 그 줄을 `Read(**/.env.local)`처럼 좁힌다.
- **설정 파일은 엄격한 JSON이다.** 주석(`//`)이나 마지막 쉼표가 있으면 문법 오류가 나서 그 파일의 설정이 적용되지 않는다.

확인 창에서 "다시 묻지 않기"를 고르면 그 규칙은 `.claude/settings.local.json`에 저장된다. 이 파일은 나만 쓰는 것이라 `.gitignore`에 넣어 둔다.

지금 적용된 규칙은 터미널에서 `claude`를 띄우고 `/permissions`를 치면 볼 수 있다. 규칙마다 어느 파일에서 왔는지도 나온다.

## 해 본 결과

2026-12-04, 이 저장소에서.

- **처음 생각이 틀렸다.** `git status`, `ls`를 허용 목록에 넣으려 했는데, 공식 문서를 보니 이미 묻지 않는 명령이었다. 넣어도 달라지는 게 없다. 그래서 실제로 확인 창이 뜨는 명령(커밋, 브랜치 만들기)만 넣었다.
- **넣을 명령은 실제 작업에서 골랐다.** 이날 폴더 구조를 만들고 커밋하면서 쓴 명령 중 읽기 전용이 아닌 것은 `git checkout -b`, `git add`, `git commit`, `git merge`, `git branch -d`, `git push`였다. 앞의 셋은 허용, 푸시는 묻기로 정했고, 합치기와 브랜치 지우기는 드물게 써서 기본값(물어봄)으로 뒀다.
- **적용은 사람이 한다.** 클로드가 자기 권한을 스스로 넓히지 않도록, 클로드는 틀 파일만 만들고, `.claude/settings.json`에 넣는 것은 사람이 한다. 처음에는 `cp`로 복사했다(아래 "나중에 알게 된 것").
- **나중에 알게 된 것 (2026-12-07).** 처음에는 읽기 금지 규칙이 비밀 파일을 "아예 못 읽게" 한다고 적었다. 보안 분야를 조사하다가 공식 문서에 빈틈이 적혀 있는 것을 보고 고쳤다. 같은 날 브랜치 전체 검토에서 두 가지를 더 고쳤다. "푸시는 항상 묻는다"도 실제보다 센 말이었고(위 규칙), 처음 틀의 `Read(./.env)`는 하위 폴더의 `.env`를 막지 못했다. 그래서 틀을 `Read(**/.env)` 꼴로 바꿨다.
- **나중에 알게 된 것 (2026-12-07, 3단계).** `cp`로 복사하면 그 프로젝트에 이미 있던 설정이 지워진다. 그래서 틀을 묻기·금지와 허용 둘로 나누고, 없는 규칙만 더하는 합치기 스크립트로 바꿨다.
- **아직 확인 못 한 것.** 이 세션은 자동 모드(클로드가 스스로 판단해 진행하고 확인 창이 거의 안 뜨는 방식)여서, 확인 창이 얼마나 줄었는지는 재 보지 못했다. 수동 모드로 작업할 때 다시 확인해야 한다. JSON 문법 검사만 통과시켰다.

## 근거

- [권한 설정 공식 문서](https://code.claude.com/docs/en/permissions): 규칙 쓰는 법, 적용 순서, 원래 묻지 않는 읽기 전용 명령 목록
- [설정 파일 공식 문서](https://code.claude.com/docs/en/settings): 설정 파일 위치와 우선순위, 목록이 합쳐지는 방식
- [권한 모드 공식 문서](https://code.claude.com/docs/en/permission-modes): 수동, 자동 등 모드별 차이
