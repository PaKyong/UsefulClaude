# templates/project

프로젝트 하나에만 쓸 설정을 모아 두는 곳이다. 여기 있는 파일은 쓰려는 프로젝트의 최상위 폴더 아래 같은 자리에 복사한다.

예:

| 여기 | 복사할 곳 |
|---|---|
| `templates/project/CLAUDE.md` | `<프로젝트>/CLAUDE.md` |
| `templates/project/.claude/settings.json` | `<프로젝트>/.claude/settings.json` |
| `templates/project/.claude/skills/<이름>/` | `<프로젝트>/.claude/skills/<이름>/` |

`.claude/settings.json`은 git에 올려 팀과 같이 쓰는 설정이고, 나만 쓸 설정은 `.claude/settings.local.json`에 둔다.
