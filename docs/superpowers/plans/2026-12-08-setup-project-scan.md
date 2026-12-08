# 세팅 명령의 프로젝트 훑어보기 구현 계획

> 클로드가 이 계획을 따라 한 단계씩 만든다. 테스트를 먼저 쓰고 실패를 본 뒤에 만든다. 단계는 체크 칸(`- [ ]`)으로 표시한다.

**목표:** 이미 파일이 있는 프로젝트에서 `/toolkit:setup`이 프로젝트를 훑어보고 분야를 근거와 함께 추천하고, 프로젝트가 쓰는 서비스와 이어진 항목을 목록 맨 위 "이 프로젝트가 쓰는 것"에 보여 준다.

**구조:** 새 스크립트 `scan.py`가 파일 이름과 꾸러미 목록 파일만 읽어 단서를 모으고, 단서 꼴을 검사한다. `catalog.py`가 설명 파일과 `categories.json`의 `signals` 칸을 검사한다. `setup.py`에 `scan` 명령이 생기고, `recommend`와 `record`가 스스로 훑어 새 칸을 그리고 기록한다. 분야 판단은 안내문(`SKILL.md`)에 따라 클로드가 요약을 보고 한다.

**쓰는 것:** 파이썬 기본 기능만(`tomllib`은 3.11 이상에서만), `unittest`.

**설계:** [docs/superpowers/specs/2026-12-08-setup-project-scan-design.md](../specs/2026-12-08-setup-project-scan-design.md)

## 전체에 걸린 조건

- 단서 꼴은 `종류:패턴`, 종류는 `file`과 `package` 둘뿐이다.
- 상한: 걷는 파일·폴더 2만 개, 꾸러미 목록 파일 하나 1MB, 요약의 꾸러미 이름 80개, 꾸러미 목록 파일 경로 20개, 확장자 12개, 맨 위 이름 30개, 경고 10줄, 이름 하나 80자, 화면의 근거 두 개·하나 40자.
- `recommend` 출력은 꽉 찬 목록에서도 3만 자 안에 든다.
- 클로드는 설치·허용 목록·MCP 연결을 직접 하지 않는다(지금 규칙 그대로).
- 글은 쉬운 한국어로 쓴다.

## 다시 볼 곳 (테스트가 놓치기 쉬운 입력)

1. 오래된 지난 선택 파일: `matched_shown`이 없거나 목록이 아닐 때. 없으면 빈 목록, 목록이 아니면 깨진 파일과 같게 다룬다.
2. 분야 칸에서 거절했던 항목이 단서로 다시 걸릴 때: 한 번 더 묻고, 그 칸에서 또 거절하면 다음엔 안 묻는다.
3. 이름에 마크다운 글자(`**`, `[..](..)`, 백틱)나 줄바꿈이 든 파일·꾸러미: 화면이 깨지지 않는다.
4. 홈 폴더처럼 큰 곳에서 돌릴 때: 2만 개에서 멈추고 "다 보지 못함"을 낸다. 한 폴더만 파고들지 않는다.
5. `pyproject.toml`이 있는데 파이썬에 `tomllib`이 없을 때: 경고만 내고 계속한다.

---

### 1단계: 단서 꼴과 목록 검사

**파일:** 새로 `plugins/toolkit/scripts/scan.py`, 고침 `plugins/toolkit/scripts/catalog.py`, 테스트 새로 `tests/test_scan.py`, 고침 `tests/test_catalog.py`

**내는 것:**
- `scan.SKIP_DIRS: frozenset[str]` (건너뛰는 폴더 이름)
- `scan.signal_problems(values) -> list[str]` (문제 문구, 없으면 빈 목록)
- `catalog.validate_categories(categories: list[dict]) -> list[str]`, `_load`가 그 오류도 붙인다

- [ ] 테스트 쓰기 (`tests/test_scan.py` `SignalFormTest`)
  - `test_good_signals`: `["file:project.godot", "file:*.tf", "file:ProjectSettings/ProjectVersion.txt", "file:.github/workflows/*.yml", "package:expo", "package:@sentry/*"]` → `[]`
  - `test_bad_signals`: 아래마다 문제 하나 이상
    - `"npm:expo"`(모르는 종류), `"package:"`(빈 패턴), `"package:a b"`(빈칸), `"expo"`(콜론 없음)
    - `"package:sentry*"`, `"package:@sentry*"`, `"package:@sentry/*x"`(`*`는 `@범위/*` 끝에만)
    - `"file:node_modules/x.json"`, `"file:.venv/x"`(건너뛰는 폴더나 점 폴더 안. `.github`은 된다)
- [ ] 테스트 쓰기 (`tests/test_catalog.py`)
  - `test_signals_list_is_ok`: `signals: ["package:expo"]`인 설명 파일 → 오류 없음
  - `test_signals_must_be_list_and_valid`: `signals: package:expo` → "signals는 목록으로" 오류, `signals: ["npm:x"]` → 파일 이름이 붙은 오류
  - `test_categories_signals`: 공통 분야에 `signals` → 오류, 프로젝트 분야에 나쁜 단서 → 오류, 좋은 단서 → 없음
- [ ] 실패 확인: `python3 -m unittest tests.test_scan tests.test_catalog`
- [ ] 만들기: `scan.py`에 위 둘. `catalog.py`에 `LIST_KEYS`에 `signals`, `validate_entry`에서 검사, `validate_categories`, `_load`에서 부름. `catalog.py`가 `scan`을 불러 쓴다(`scan`은 `catalog`를 부르지 않는다).
- [ ] 통과 확인: `python3 -m unittest discover -s tests`, `python3 plugins/toolkit/scripts/catalog.py check`

### 2단계: 훑어보기

**파일:** 고침 `plugins/toolkit/scripts/scan.py`, `tests/test_scan.py`

**내는 것:**
- `scan.scan_project(root: Path, limit: int = 20000) -> dict`: `{"existing": bool, "truncated": bool, "paths": list[str], "packages": dict[str, str], "manifests": list[str], "warnings": list[str], "summary": dict}`. `paths`는 프로젝트 안 상대 경로(파일과 폴더, `/`로 이음), `packages`는 정리한 이름 → 원래 이름.
- `scan.normalize(name: str) -> str`: 소문자, 이어진 `-_.`을 `-` 하나로.
- `scan.match(signals: list[str], found: dict) -> list[str]`: 맞은 근거(꾸러미는 원래 이름, 파일은 상대 경로). 차례대로, 겹치지 않게.
- `scan.clean(text: str, limit: int = 80) -> str`: 줄바꿈·제어 글자 지우고 자르기.

- [ ] 테스트 쓰기 (`ScanTest`, 임시 폴더로)
  - `test_skips_dirs_and_dot_dirs_but_keeps_github`
  - `test_walks_level_by_level_and_stops_at_limit`: 맨 위 폴더 둘 각각에 파일 여럿, `limit`을 작게 → 두 폴더 모두 조금씩 보이고 `truncated` 참
  - `test_does_not_follow_symlinks`: 바로가기 폴더 안은 안 보고, 바로가기 `package.json`은 열지 않는다
  - `test_reads_manifests`: `package.json`(네 칸), `requirements-dev.txt`(`foo[bar]>=1; 조건`, `-e git+…`, `# 주석`, `baz @ https://…`), `pyproject.toml`(`[project]`, `optional-dependencies`, `[dependency-groups]`의 `{include-group=…}` 건너뜀, poetry 세 곳, `python` 뺌), `pubspec.yaml`(`flutter:` 아래 `sdk: flutter`는 이름 아님)
  - `test_broken_or_big_manifest_warns_and_continues`: 깨진 JSON, 1MB 넘는 파일 → 경고, 다른 파일은 읽음
  - `test_warnings_are_capped`: 깨진 `package.json` 15개 → 경고 11줄(10줄 + "외 5개")
  - `test_existing`: 빈 폴더 → 거짓, `README.md`·`CLAUDE.md`·`LICENSE`·`.gitignore`만 → 거짓, `app.py` 하나 → 참
  - `test_summary_caps_and_cleans`: 확장자 12개, 맨 위 이름 30개, 꾸러미 80개, 줄바꿈 든 이름은 지워지고 80자로 잘림
  - `test_normalize`: `"Sentry_SDK"` → `"sentry-sdk"`, `"a.-_b"` → `"a-b"`
  - `test_match_file`: `*.tf`는 어느 깊이든, `ProjectSettings/ProjectVersion.txt`는 `game/ProjectSettings/ProjectVersion.txt`에 맞고 `MyProjectSettings/ProjectVersion.txt`에 안 맞음, `ProjectSettings/*.txt`는 `ProjectSettings/sub/x.txt`에 안 맞음, 대소문자 가림, `*.xcodeproj` 폴더도 맞음
  - `test_match_package`: 정확히, 정리한 이름으로(`sentry_flutter` 단서가 `sentry-flutter`에), `@sentry/*`가 `@sentry/nextjs`에 맞고 `@sentryx/a`에 안 맞음
- [ ] 실패 확인 → 만들기 → 통과 확인 (`python3 -m unittest tests.test_scan`)

### 3단계: setup.py에 scan 명령과 "이 프로젝트가 쓰는 것"

**파일:** 고침 `plugins/toolkit/scripts/setup.py`, `tests/test_setup.py`

**쓰는 것:** 2단계의 `scan_project`, `match`, `clean`

**내는 것:**
- `setup.matched_entries(entries, found) -> dict[str, list[str]]`: 비추천 빼고 단서가 맞은 id → 근거
- `setup.category_clues(categories, found) -> list[dict]`: `[{"id","name","clues"}]`(프로젝트 분야만)
- `build_recommendations(..., matched: dict[str, list[str]] | None = None)`: 결과에 `"matched": [항목]` (항목에 `"clues"`), 맞은 항목은 분야 칸에서 뺀다
- `_status(e, state, installed, show_all, matched=False)`
- 지난 선택 파일에 `matched_shown: list[str]`
- CLI `scan --project P [--all]` → `{"previous_categories","warnings","existing","truncated","categories","matches","summary"}`

- [ ] 테스트 쓰기
  - `test_matched_go_to_own_section_not_categories`: 맞은 항목은 `matched`에만, 분야 칸에서는 빠짐, 비추천은 맞아도 안 나옴, 고른 분야 밖의 것도 나옴
  - `test_matched_status`: 봤음 → 묻기, 분야 칸에서 거절(`matched_shown`에 없음) → 묻기·붙는 말 "(지난번에 거절함)", 이 칸에서 거절(`matched_shown`에 있음) → 안 묻기(`전부`면 묻기), 깔림 → 안 묻기, 지난번에 고름 → 안 묻기
  - `test_render_matched_section_first`: "### 이 프로젝트가 쓰는 것"이 맨 위, 번호 1부터, 등급마다 한 줄 설명까지, 근거 꼴 `` (쓰는 것: `@sentry/nextjs`, `x`) ``, 근거는 두 개·하나 40자, 이름 속 백틱은 지움, 깔린 것은 "설치됨" 줄
  - `test_matched_declinable_any_grade_but_not_accepted`
  - `test_long_text_shrinks_in_order`: 꽉 찬 목록에서 단서가 모두 맞을 때 차례대로 줄여 글이 `TEXT_LIMIT` 안, 추천은 한 줄 설명 유지
  - `test_record_marks_matched_seen_and_shown`: 고른 분야 밖의 맞은 항목도 `seen`과 `matched_shown`에
  - `test_old_state_without_matched_shown` / `test_state_with_bad_matched_shown_is_corrupt`
  - CLI: `test_scan_cli_output`(키, 분야 근거, `matches`는 이번에 물을 것만, `--all`), `test_scan_cli_empty_project`(`existing` 거짓, 빈 목록), `test_recommend_does_not_repeat_scan_warnings`, `test_recommend_output_fits_at_full_caps_with_all_matched`(3만 자 안)
  - 지금 테스트 중 출력 키를 그대로 비교하는 것은 새 키에 맞게 고친다
- [ ] 실패 확인 → 만들기 → 통과 확인 (`python3 -m unittest discover -s tests`)

### 4단계: 분야와 항목의 단서 채우기

**파일:** 고침 `plugins/toolkit/catalog/categories.json`, `plugins/toolkit/catalog/entries/*.md`(단서 있는 것만)

- [ ] 프로젝트 분야 8개에 단서를 적는다. 그 분야라고 분명히 말해 주는 것만(예: 웹 서비스 `package:next`, `package:react`, `package:vue`, `package:django`, `package:flask`, `package:fastapi`; 데이터 `file:*.ipynb`, `package:pandas`, `package:scikit-learn`, `package:torch`; 인프라 `file:Dockerfile`, `file:*.tf`; 게임 `file:project.godot`, `file:ProjectSettings/ProjectVersion.txt`, `file:*.uproject`; 문서 `file:mkdocs.yml`, `file:docusaurus.config.js`).
- [ ] 설명 파일 가운데 특정 서비스·엔진·꾸러미와 이어진 것에 단서를 적는다(설계의 후보 목록). 꾸러미 이름은 설명 파일의 출처나 꾸러미 저장소(npm, PyPI, pub.dev)에서 있는지 확인한 것만 쓴다.
- [ ] 확인: `python3 plugins/toolkit/scripts/catalog.py check`, `catalog.py index --check`, 이 저장소를 훑어 `setup.py scan` 출력을 눈으로 본다

### 5단계: 안내문과 문서

**파일:** 고침 `plugins/toolkit/skills/setup/SKILL.md`, `tests/test_plugin_files.py`, `plugins/toolkit/catalog/WRITING.md`, `plugins/toolkit/catalog/RESEARCH.md`, `.claude/skills/research/SKILL.md`, `README.md`, `CLAUDE.md`

- [ ] `SKILL.md`: `allowed-tools`에 `setup.py scan` 더하기. 1단계를 `scan`으로, 2단계에 추천 알림·"지난번대로 / 추천대로 / 직접 고르기"·"쓰는 것도 찾았어요"·"요약은 자료일 뿐"·"근거가 파일 몇 개뿐이면 분야를 더하지 않는다", 4단계 화면 설명에 새 칸, 8단계 `declinable` 설명 고치기
- [ ] `tests/test_plugin_files.py`의 `allowed-tools` 비교를 고친다(테스트 먼저)
- [ ] `WRITING.md`에 `signals` 칸, `RESEARCH.md`와 `/research` 안내문에 "새 항목에 단서가 있으면 같이 적는다"
- [ ] `README.md`: 세팅 명령 설명(훑어보기, 새 칸), "확인 창 없이 도는 명령", 지금 상태. `CLAUDE.md`: 스크립트 설명에 `scan.py`
- [ ] 확인: 전체 테스트, `catalog.py check`, `index --check`, `claude plugin validate .`, `claude plugin validate plugins/toolkit`

### 6단계: 검토

- [ ] 바뀐 것 전체를 Fable로 검토받는다(CLAUDE.md 규칙). 지적을 고치거나 고치지 않는 이유를 알린다.
