# plugins/toolkit/templates/project

프로젝트 하나에만 쓸 설정 틀을 모아 두는 곳이다.

| 틀 | 들어가는 곳 | 넣는 법 |
|---|---|---|
| `permissions-guard.json` (묻기·금지 규칙) | `<프로젝트>/.claude/settings.json` | 합치기 스크립트. 클로드가 확인받고 넣어도 된다 |
| `permissions-allow.json` (허용 목록) | `<프로젝트>/.claude/settings.json` | 합치기 스크립트. 사람이 터미널에서 직접 실행한다 |

설정 틀은 복사하지 않고 합친다. 복사하면 그 프로젝트에 이미 있던 설정이 지워진다.

```bash
python3 plugins/toolkit/scripts/merge_settings.py plugins/toolkit/templates/project/permissions-guard.json .claude/settings.json
```

설정 말고 그대로 놓아도 되는 파일(예: `CLAUDE.md`, `.claude/skills/<이름>/`)이 생기면 프로젝트의 같은 자리에 둔다. 이미 있으면 덮어쓰지 말고 필요한 부분만 합친다.

`.claude/settings.json`은 git에 올려 팀과 같이 쓰는 설정이고, 나만 쓸 설정은 `.claude/settings.local.json`에 둔다.
