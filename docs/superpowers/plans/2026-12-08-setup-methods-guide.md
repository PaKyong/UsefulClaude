# 세팅에서 방법을 빼고 안내 문서로 주기 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `/toolkit:setup`이 깔 것만 고르게 하고, 끝날 때 고른 도구와 방법 쓰는 법을 모은 `.claude/toolkit-guide.md`를 쓰게 한다.

**Architecture:** 설명 파일에 시작하는 법(`start`)을 더하고 `catalog.py`가 검사한다. `setup.py`는 목록에서 방법을 빼고, 새 함수 `guide`가 안내 문서 글을 그린다. `record` 명령이 지난 선택 기록과 같이 문서를 쓴다. 클로드는 글을 옮기기만 한다.

**Tech Stack:** 파이썬 3 기본 기능만, `unittest`.

**Spec:** [docs/superpowers/specs/2026-12-08-setup-methods-guide-design.md](../specs/2026-12-08-setup-methods-guide-design.md)

## Global Constraints

- `start`: 맨 위 항목 한 줄, 200자까지. 추천·써 볼 만함은 꼭 적는다. 지켜보기·비추천은 없어도 된다. 셸 기호는 막지 않는다.
- `start`를 채울 때 등급과 `checked`는 바꾸지 않는다. 본문 → 첫째 출처 하나 → 그래도 모르면 사용자에게 묻기, 이 차례만 쓴다. 지어내지 않는다.
- 안내 문서 경로: `<프로젝트>/.claude/toolkit-guide.md`. 매번 통째로 새로 쓴다. 깔렸는지는 적지 않는다.
- 방법(`kind: method`)은 세팅 화면, 번호, 거절로 적을 목록(`declinable`), 기록의 고름·거절(`decisions`)에 들어가지 않는다. "봤음"(`seen`)에는 지금처럼 적는다.
- `setup.py recommend` 출력은 분야가 다 찬 목록으로 모든 분야를 골라도 3만 자 아래(지금 테스트 그대로).
- 글은 쉬운 한국어(`~/.claude/CLAUDE.md`).
- 커밋하지 않는다. 다 끝난 뒤 사용자에게 묻는다(지금 `main`이므로 커밋한다면 브랜치를 먼저 만든다).

## Review Focus

- 지난 기록에 방법의 고름·거절이 남은 프로젝트(이번 변경 전에 세팅한 곳): 방법이 화면에 다시 나오거나 "고른 도구"에 끼면 안 된다. → Task 4 `test_guide_tools_skip_methods_and_rejected`
- 처음 세팅: "(새로 들어옴)"이 모든 방법에 붙으면 안 된다. → Task 4 `test_guide_new_mark_only_after_first_setup`
- 물을 깔 것이 하나도 없는 다시 실행: 목록 글은 비어도 `method_count`는 나와야 하고, 기록 단계에서 문서는 써야 한다. → Task 3 `test_nothing_to_ask_still_counts_methods`, Task 4 `test_record_cli_writes_guide`
- 지난 선택 파일이 깨진 프로젝트: 기록이 멈추면 안내 문서도 쓰지 않아야 한다. → Task 4 `test_record_cli_corrupt_state_writes_no_guide`
- 권한 설정 틀을 고른 경우: 이 저장소 안의 경로가 담긴 `install` 글이 문서에 나오면 안 된다. → Task 4 `test_guide_install_lines`

---

### Task 1: 추천·써 볼 만함 58개에 `start` 채우기

**Files:**
- Modify: `plugins/toolkit/catalog/entries/*.md` 중 `verdict`가 `recommended`나 `try`인 58개

**Interfaces:**
- Produces: 58개 설명 파일의 맨 위 항목에 `start: <한 줄>`. 자리는 `summary:` 바로 다음 줄.

- [ ] **Step 1: 대상 목록 뽑기**

Run: `cd plugins/toolkit/catalog/entries && grep -l '^verdict: \(recommended\|try\)' *.md | wc -l`
Expected: `58`

- [ ] **Step 2: 채우기**

설명 파일마다 본문을 읽고 `start`를 쓴다. 여러 에이전트에 나눠 맡겨도 된다(분야별로 15개 안팎씩). 맡길 때 이 Task의 규칙과 Spec의 "1. 설명 파일" 칸을 같이 준다.

- 처음 해 볼 것: 칠 명령, 누를 단축키, 클로드에게 할 말. 까는 명령은 적지 않는다(`install`에 있다).
- 저절로 도는 것(훅, 알아서 불리는 스킬): "따로 할 것은 없다. ○○할 때 저절로 ○○한다".
- 본문만으로 모르면 `sources`의 첫째 링크 하나만 연다. `checked`는 바꾸지 않는다.
- 그래도 모르면 비워 두고 "모르는 것" 목록에 id와 이유를 적는다.
- 줄을 바꾸지 않는다. `#`, `- `, `[`로 시작하지 않는다(맨 위 항목 문법이 다르게 읽는다). 200자까지.

- [ ] **Step 3: 모르는 것을 사용자에게 묻기**

"모르는 것" 목록이 비어 있지 않으면 id, 무엇을 봤는지, 한 줄 제안을 표로 보여 주고 답을 받아 채운다. 답을 받기 전에는 Task 2의 검사를 켜지 않는다.

- [ ] **Step 4: 확인**

Run: `python3 -c "import sys; sys.path.insert(0, 'plugins/toolkit/scripts'); import catalog; from pathlib import Path; [print(p.name) for p in sorted(Path('plugins/toolkit/catalog/entries').glob('*.md')) for e in [catalog.parse_entry(p)] if (e.get('verdict') in ('recommended', 'try') and not e.get('start')) or len(e.get('start') or '') > 200 or isinstance(e.get('start'), list)]"`
Expected: 아무것도 안 나옴(빠졌거나, 200자를 넘거나, 목록으로 읽힌 것이 없다)

Run: `python3 plugins/toolkit/scripts/catalog.py check`
Expected: 문제 없음(`start`를 아직 검사하지 않지만 문법이 깨지지 않았는지 본다)

Run: `git diff --stat -- plugins/toolkit/catalog/entries | tail -1` 와 `git diff -- plugins/toolkit/catalog/entries | grep '^[-+]' | grep -v '^+start: \|^+++\|^---'`
Expected: 58 files changed, 둘째 명령은 아무것도 안 나옴(`start` 줄 말고 바뀐 것이 없다)

---

### Task 2: `start` 검사와 쓰는 법 글

**Files:**
- Modify: `plugins/toolkit/scripts/catalog.py` (`MAX_LENGTH`, `validate_entry`)
- Modify: `plugins/toolkit/catalog/WRITING.md` (모양 예시, 맨 위 항목 표, 새 칸 "시작하는 법 적는 법")
- Modify: `plugins/toolkit/catalog/RESEARCH.md` (확인하는 에이전트가 볼 것에 한 항목)
- Modify: `.claude/skills/research/SKILL.md` ("지킬 것"에 한 줄)
- Test: `tests/test_catalog.py`; 고칠 수 있는 곳 `tests/test_ask.py`, `tests/test_research.py`, `tests/test_setup.py`의 설명 파일 만드는 도우미

**Interfaces:**
- Consumes: Task 1의 `start` 줄
- Produces: `catalog.MAX_LENGTH["start"] == 200`, `catalog.START_REQUIRED = ("recommended", "try")`

- [ ] **Step 1: 실패하는 테스트 쓰기** (`tests/test_catalog.py`)

먼저 `SAMPLE`과 `good()`에 `start`를 더한다(`start: 만들고 싶은 것을 말하면 질문부터 한다`). 그다음:

```python
def test_start_required_for_recommended_and_try(self):
    for verdict in ("recommended", "try"):
        entry = good(verdict=verdict, evidence="multiple")
        del entry["start"]
        errs = validate_entry(entry, IDS)
        self.assertEqual(len(errs), 1, errs)
        self.assertIn("start", errs[0])

def test_start_optional_for_watch_and_rejected(self):
    for verdict in ("watch", "rejected"):
        entry = good(verdict=verdict)
        del entry["start"]
        self.assertEqual(validate_entry(entry, IDS), [])

def test_start_length_limit(self):
    self.assertEqual(validate_entry(good(start="가" * 200), IDS), [])
    errs = validate_entry(good(start="가" * 201), IDS)
    self.assertEqual(len(errs), 1)
    self.assertIn("200", errs[0])

def test_start_may_have_backticks_and_shell_characters(self):
    self.assertEqual(validate_entry(good(start="`/plan 할 일` 또는 `a | b`"), IDS), [])

def test_start_as_list_is_error(self):
    errs = validate_entry(good(start=["가", "나"]), IDS)
    self.assertTrue(any("start" in e for e in errs), errs)
```

- [ ] **Step 2: 실패 확인**

Run: `python3 -m unittest tests.test_catalog -v 2>&1 | tail -5`
Expected: `test_start_required_for_recommended_and_try`, `test_start_length_limit` FAIL

- [ ] **Step 3: 구현**

`catalog.py`: `MAX_LENGTH`에 `"start": 200`을 더한다(기존 길이 검사가 문구를 만든다). `START_REQUIRED = ("recommended", "try")`를 두고, `validate_entry`에서 `verdict`가 그 안에 있고 `start`가 비었으면 `"start 항목이 없다 (추천과 써 볼 만함은 시작하는 법을 꼭 적는다)"`. 목록 꼴은 기존 "값 하나만 적는다" 검사가 이미 막는다.

- [ ] **Step 4: 통과 확인, 다른 테스트 도우미 맞추기**

Run: `python3 -m unittest discover -s tests 2>&1 | tail -3`
Expected: `OK`. 깨지는 테스트가 있으면 그 파일의 설명 파일 만드는 도우미(`test_ask.py`의 `entry`, `test_research.py`의 `entry`/`entry_text`, `test_setup.py`의 `write_catalog`)가 `start`를 기본으로 넣게 고친다. 테스트의 뜻은 바꾸지 않는다.

Run: `python3 plugins/toolkit/scripts/catalog.py check`
Expected: 문제 없음

- [ ] **Step 5: 글 고치기**

- `WRITING.md`: 모양 예시에 `start:` 줄, 맨 위 항목 표에 `start` 줄(Spec 1의 표 그대로), "### 시작하는 법 적는 법" 칸(Task 1 Step 2의 다섯 규칙과 Spec의 두 예). `install` 칸 설명 위의 "세팅 명령이 읽는다" 문단 옆에 "`start`는 세팅이 끝날 때 쓰는 안내 문서에 나온다" 한 줄.
- `RESEARCH.md`의 확인하는 에이전트 목록에: "`start`(시작하는 법)가 본문과 공식 안내에 적힌 것과 맞는가. 까는 명령을 적지 않았는가."
- `.claude/skills/research/SKILL.md`의 설명 파일 쓰는 규칙 목록에: "추천·써 볼 만함은 `start`(시작하는 법)를 적는다(`WRITING.md`)."
- `plugins/toolkit/skills/ask/SKILL.md`는 고치지 않는다. 초안을 WRITING.md대로 쓰고, 초안 검사(`ask.py check`)가 `catalog.validate_entry`를 쓰므로 빠지면 걸린다.

---

### Task 3: 세팅 목록에서 방법 빼기

**Files:**
- Modify: `plugins/toolkit/scripts/setup.py` (`build_recommendations`, `_draw`, `render`, `main`의 `scan`·`recommend`, `METHODS_TITLE` 지우기)
- Test: `tests/test_setup.py`

**Interfaces:**
- Produces:
  - `is_method(e: dict) -> bool`
  - `guide_methods(entries: list[dict], categories: list[dict], chosen: list[str], state: dict, matched: dict[str, list[str]] | None) -> dict` → `{"matched": [item], "categories": [{"id": str, "name": str, "items": [item]}], "watch": [str]}`. item은 `{"id", "name", "verdict", "summary", "start", "home", "new": bool}`, `matched`의 item에는 `"clues": [str]`도. `home`은 `sources`의 첫째(없으면 `None`).
  - `build_recommendations(...)` 결과에 `"method_count": int` (= `guide_methods`의 matched와 categories 안 item 수의 합)
  - `GUIDE_FILE = Path(".claude/toolkit-guide.md")`
  - `recommend` 출력 JSON에 `"method_count"`

`guide_methods` 규칙(Spec 3 "깔 것 없이 쓰는 법 칸"): 추천·써 볼 만함 방법만. 단서가 맞은 방법은 분야와 상관없이 `matched`로, 거기 든 것은 분야 칸에서 뺀다. 분야 칸은 `_ordered_categories`와 `_placed`를 그대로 쓴다(처음 걸리는 분야 하나에만). 분야 안 차례는 등급(추천 먼저), 같은 등급은 이름. `watch`는 고른 분야와 공통 분야에 놓인 지켜보기 방법의 이름(같은 차례). `new`는 `state["seen"]`이 비어 있지 않고 id가 거기 없을 때만 참.

- [ ] **Step 1: 테스트 도우미 바꾸기**

`entry()`의 기본 `kind`를 `"tool"`로 바꾼다(지금 테스트 대부분이 "목록에 나오는 항목"으로 방법을 쓰고 있어서). 방법이 필요한 곳은 `kind="method"`를 준다. `write_catalog`는 방법이 아닌 것에 `install`(`npm install x`)과 `scope`(`user`)도 기본으로 넣는다. `test_tools_then_methods_with_continuous_numbers`는 지운다(아래 새 테스트가 대신한다).

도우미를 바꾸면 깨지는 기존 테스트는 그 테스트의 뜻을 지켜 고친다. 미리 아는 것:

- `test_empty_category_and_section_are_left_out`: `plugin("p", ["docs"])` 하나로 그리고, 빈 분야 `**기획·설계**`가 없는지만 본다.
- `CommandLineTest.signal_catalog`의 `godot`: `kind="method"`를 준다(방법이 `matches`에서 빠지는지 보는 데 쓴다).

- [ ] **Step 2: 실패하는 테스트 쓰기**

```python
# RenderTest
def test_methods_not_listed_and_guide_line_at_end(self):
    view = self.view([plugin("p", ["planning"]), entry("m", ["docs"], kind="method"), plugin("q", ["docs"])])
    self.assertEqual(view["numbers"], ["q", "p"])
    self.assertNotIn("### 방법", view["text"])
    self.assertNotIn(" M — ", view["text"])
    self.assertTrue(view["text"].endswith(
        "깔 것 없이 쓰는 법 1개는 끝날 때 `.claude/toolkit-guide.md`에 모아 드려요."))

def test_no_guide_line_without_methods(self):
    text = self.view([plugin("p", ["docs"])])["text"]
    self.assertNotIn("toolkit-guide.md", text)

def test_nothing_to_ask_still_counts_methods(self):
    state = empty_state()
    state["seen"] = {"p": "recommended"}
    result = build_recommendations([plugin("p", ["docs"]), entry("m", ["docs"], kind="method")],
                                   CATEGORIES, ["docs"], state, None, False)
    self.assertEqual((setup.render(result)["text"], result["method_count"]), ("", 1))

def test_methods_never_declinable(self):
    state = empty_state()
    state["decisions"] = {"m": "declined"}
    view = self.view([entry("m", ["docs"], kind="method"), plugin("p", ["docs"])], state=state, show_all=True)
    self.assertEqual((view["numbers"], view["declinable"]), (["p"], ["p"]))

# MatchedTest
def test_matched_methods_left_out_of_list(self):
    entries = [signaled(entry("m", ["game"], kind="method"), "package:x"), signaled(plugin("p", ["game"]), "package:x")]
    result = build_recommendations(entries, CATEGORIES, [], empty_state(), None, False,
                                   matched_entries(entries, found_with(packages=["x"])))
    self.assertEqual([i["id"] for i in result["matched"]], ["p"])
    self.assertEqual(result["method_count"], 1)

# 새 class GuideMethodsTest
def test_guide_methods_grades_order_and_watch(self):
    entries = [
        entry("t", ["docs"], "try", kind="method"), entry("r", ["docs"], kind="method"),
        entry("w", ["planning"], "watch", kind="method"), entry("x", ["docs"], "rejected", kind="method"),
        entry("g", ["game"], kind="method"), plugin("p", ["docs"]),
    ]
    got = setup.guide_methods(entries, CATEGORIES, ["docs"], empty_state(), None)
    docs = [c for c in got["categories"] if c["id"] == "docs"][0]
    self.assertEqual([i["id"] for i in docs["items"]], ["r", "t"])
    self.assertEqual([c["id"] for c in got["categories"]], ["docs"])
    self.assertEqual((got["matched"], got["watch"]), ([], ["W"]))

def test_guide_methods_matched_on_top_once(self):
    entries = [signaled(entry("m", ["docs"], kind="method"), "package:x")]
    got = setup.guide_methods(entries, CATEGORIES, ["docs"], empty_state(), {"m": ["x"]})
    self.assertEqual([(i["id"], i["clues"]) for i in got["matched"]], [("m", ["x"])])
    self.assertEqual(got["categories"], [])

def test_guide_new_mark_only_after_first_setup(self):
    entries = [entry("old", ["docs"], kind="method"), entry("fresh", ["docs"], kind="method")]
    first = setup.guide_methods(entries, CATEGORIES, ["docs"], empty_state(), None)
    self.assertFalse(any(i["new"] for c in first["categories"] for i in c["items"]))
    state = empty_state()
    state["seen"] = {"old": "recommended"}
    again = setup.guide_methods(entries, CATEGORIES, ["docs"], state, None)
    self.assertEqual({i["id"]: i["new"] for c in again["categories"] for i in c["items"]}, {"old": False, "fresh": True})
```

`test_scan_cli_output`을 고친다: `godot`(방법)은 `matches`에서 빠져 `matches`는 `sentry` 하나, `match_count`는 1. `--declined sentry,godot`은 그대로 두고(방법 id가 와도 멈추지 않아야 한다), `--all`로 다시 본 `matches`는 `["sentry"]`.

- [ ] **Step 3: 실패 확인**

Run: `python3 -m unittest tests.test_setup -v 2>&1 | tail -5`
Expected: 새 테스트들 FAIL(`guide_methods` 없음, `method_count` 없음 등)

- [ ] **Step 4: 구현**

- `build_recommendations`: `hit`과 `_placed`에 넘기는 목록에서 방법을 뺀다. 결과에 `method_count`.
- `_draw`: 방법 칸 고리를 없애고 깔 것 칸 하나만 그린다. `TOOLS_TITLE`은 그대로.
- `render(result)`: 고른 `view`의 `text`가 비어 있지 않고 `result.get("method_count", 0) > 0`이면 끝에 빈 줄과 `GUIDE_LINE.format(n=...)`을 붙인다. `GUIDE_LINE = "깔 것 없이 쓰는 법 {n}개는 끝날 때 \`.claude/toolkit-guide.md\`에 모아 드려요."`
- `main`의 `scan`: `matches`와 `match_count`는 방법을 뺀 것으로(위 `build_recommendations`를 쓰므로 저절로). `recommend`: 출력에 `"method_count": result["method_count"]`.
- 모듈 위 설명(docstring)에서 방법 이야기를 맞춘다.

- [ ] **Step 5: 통과 확인**

Run: `python3 -m unittest discover -s tests 2>&1 | tail -3`
Expected: `OK`

---

### Task 4: 안내 문서 쓰기

**Files:**
- Modify: `plugins/toolkit/scripts/setup.py` (`guide_tools`, `guide`, `write_guide`, `record`, `main`의 `record`)
- Test: `tests/test_setup.py`

**Interfaces:**
- Consumes: Task 3의 `is_method`, `guide_methods`, `GUIDE_FILE`; 기존 `install_command`, `load_state`, `record`
- Produces:
  - `guide_tools(entries: list[dict], state: dict, accepted: list[str]) -> list[dict]` → item `{"id", "name", "kind", "verdict", "summary", "start", "install", "home"}`
  - `guide(entries, categories, chosen: list[str], state: dict, accepted: list[str], matched: dict | None, today: str) -> dict` → `{"text": str, "tools": int, "methods": int}`
  - `write_guide(project: Path, text: str) -> Path`
  - `record` CLI 출력: `{"written": str, "guide": str, "tools": int, "methods": int}`

`guide_tools` 규칙: id는 `accepted`(이번에 고른 것)와 `state["decisions"]`에서 `"accepted"`인 것의 합. 목록에 있고, 방법이 아니고, 비추천이 아닌 것만. 차례는 등급(높은 쪽 먼저) 다음 이름. `install` 줄: `install_command(e)`가 있으면 백틱으로 감싼 그 명령, `kind`가 `template`이면 `TEMPLATE_INSTALL`, 그 밖은 `install` 글 그대로. `TEMPLATE_INSTALL = "\`/toolkit:setup\`에서 고르면 묻기·금지 규칙은 확인받고 넣고, 허용 목록은 직접 실행할 명령을 보여 준다"`.

`guide` 글의 고정 문구(이대로 쓴다):

```
# 이 프로젝트의 클로드 코드 안내

`/toolkit:setup`이 {today}에 썼다. 세팅을 다시 실행하면 통째로 새로 쓰므로, 고쳐 쓴 내용은 사라진다.
고른 분야: {고른 분야 이름들, 없으면 "없음"}. 늘 같이 보는 분야: {공통 분야 이름들}.
항목마다 더 알고 싶으면 `/toolkit:ask 이름`으로 물어본다.

## 고른 도구 ({n}개)
이미 깔았으면 까는 법은 건너뛴다.            ← n이 0이면 대신 "고른 도구가 없다."
### {name} · {종류 이름} · {등급 이름}
{summary}
- 시작: {start}                               ← start가 없으면 이 줄 없음
- 까는 법: {install 줄}
- 본거지: {home}                              ← home이 없으면 이 줄 없음

## 깔 것 없이 쓰는 법 ({m}개)                  ← m이 0이면 아래 대신 "넣을 방법이 없다."
### 이 프로젝트에 맞는 것                       ← matched가 있을 때만
- **{name}** · {등급 이름} — {summary} (쓰는 것: `a`, `b`){" (새로 들어옴)"}
  - 시작: {start}
  - 본거지: {home}
### {분야 이름}
- **{name}** · {등급 이름} — {summary}{" (새로 들어옴)"}
  - 시작: {start}
  - 본거지: {home}

지켜보기인 방법 {k}개는 넣지 않았다: {이름, 이름}   ← k가 0이면 없음
```

종류·등급 이름은 `catalog.KINDS`, `catalog.VERDICTS`. 칸 사이 빈 줄은 마크다운이 깨지지 않게 둔다.

- [ ] **Step 1: 실패하는 테스트 쓰기** (새 class `GuideTest`, `CommandLineTest`에 더하기)

```python
def test_guide_tools_skip_methods_and_rejected(self):
    state = empty_state()
    state["decisions"] = {"m": "accepted", "old": "accepted", "x": "accepted", "d": "declined"}
    entries = [entry("m", ["docs"], kind="method"), plugin("old", ["docs"], "try"), plugin("new", ["docs"]),
               plugin("x", ["docs"], "rejected"), plugin("d", ["docs"])]
    got = setup.guide_tools(entries, state, ["new", "gone"])
    self.assertEqual([i["id"] for i in got], ["new", "old"])

def test_guide_install_lines(self):
    entries = [plugin("p", ["docs"]), entry("t", ["security"], kind="template", install="python3 plugins/toolkit/x.py"),
               entry("o", ["docs"], kind="tool", install="npm install o")]
    lines = {i["id"]: i["install"] for i in setup.guide_tools(entries, empty_state(), ["p", "t", "o"])}
    self.assertEqual(lines["p"], "`claude plugin install p@market`")
    self.assertEqual(lines["t"], setup.TEMPLATE_INSTALL)
    self.assertEqual(lines["o"], "npm install o")

def test_guide_text_sections(self):
    m = entry("m", ["docs"], kind="method"); m["start"] = "`/m` 친다"; m["sources"] = ["https://m.example"]
    p = plugin("p", ["docs"]); p["start"] = "p 시작"
    got = setup.guide([m, p], CATEGORIES, ["docs"], empty_state(), ["p"], None, "2026-12-08")
    lines = got["text"].splitlines()
    self.assertEqual(lines[0], "# 이 프로젝트의 클로드 코드 안내")
    self.assertIn("`/toolkit:setup`이 2026-12-08에 썼다. 세팅을 다시 실행하면 통째로 새로 쓰므로, 고쳐 쓴 내용은 사라진다.", lines)
    self.assertIn("고른 분야: 문서·콘텐츠. 늘 같이 보는 분야: 기획·설계, 코드 품질, git·협업, 보안, 클로드 설정, 팀·역할 나누기와 자동화.", lines)
    for line in ("## 고른 도구 (1개)", "### P · 플러그인 · 추천", "- 시작: p 시작",
                 "- 까는 법: `claude plugin install p@market`", "## 깔 것 없이 쓰는 법 (1개)",
                 "### 문서·콘텐츠", "- **M** · 추천 — m 설명", "  - 시작: `/m` 친다", "  - 본거지: https://m.example"):
        self.assertIn(line, lines)
    self.assertEqual((got["tools"], got["methods"]), (1, 1))
    self.assertNotIn("깔림", got["text"])

def test_guide_text_empty_sections(self):
    got = setup.guide([], CATEGORIES, [], empty_state(), [], None, "2026-12-08")
    self.assertIn("고른 분야: 없음. ", got["text"])
    self.assertIn("고른 도구가 없다.", got["text"])
    self.assertIn("넣을 방법이 없다.", got["text"])

def test_record_skips_method_decisions(self):   # StateTest
    entries = self.entries() + [entry("mm", ["docs"], kind="method")]
    record(self.project, entries, CATEGORIES, ["docs"], ["mm", "a"], [], "2026-12-08", matched={"mm": ["x"]})
    data = json.loads(self.state_path.read_text(encoding="utf-8"))
    self.assertNotIn("mm", data["decisions"])
    self.assertEqual((data["seen"]["mm"], data["matched_shown"]), ("recommended", []))

def test_record_cli_writes_guide(self):          # CommandLineTest
    code, out = self.run_main("record", "--project", self.project, "--categories", "", "--accepted", "", "--declined", "")
    self.assertEqual(code, 0, out)
    result = json.loads(out)
    self.assertEqual(set(result), {"written", "guide", "tools", "methods"})
    guide = Path(result["guide"])
    self.assertEqual(guide, self.project / ".claude" / "toolkit-guide.md")
    self.assertTrue(guide.read_text(encoding="utf-8").startswith("# 이 프로젝트의 클로드 코드 안내"))
    self.assertGreater(result["methods"], 0)     # 진짜 목록의 공통 분야 방법

def test_record_cli_guide_uses_state_before_this_run(self):
    args = ("record", "--project", self.project, "--categories", "")
    self.run_main(*args)
    state_path = self.project / ".claude" / "toolkit-setup.json"
    data = json.loads(state_path.read_text(encoding="utf-8"))
    del data["seen"]["plan-mode"]                 # 진짜 목록의 공통 분야 방법
    state_path.write_text(json.dumps(data), encoding="utf-8")
    code, out = self.run_main(*args)
    self.assertEqual(code, 0, out)
    text = Path(json.loads(out)["guide"]).read_text(encoding="utf-8")
    [line] = [l for l in text.splitlines() if "(새로 들어옴)" in l]
    self.assertIn("계획 모드", line)
    code, out = self.run_main(*args)
    self.assertNotIn("(새로 들어옴)", Path(json.loads(out)["guide"]).read_text(encoding="utf-8"))

def test_record_cli_corrupt_state_writes_no_guide(self):
    path = self.project / ".claude" / "toolkit-setup.json"
    path.parent.mkdir(parents=True)
    path.write_text("{", encoding="utf-8")
    code, out = self.run_main("record", "--project", self.project, "--categories", "")
    self.assertEqual(code, 1)
    self.assertFalse((self.project / ".claude" / "toolkit-guide.md").exists())
```

`test_record_cli_accepts_empty_lists`는 위 `test_record_cli_writes_guide`와 겹치면 합친다.

- [ ] **Step 2: 실패 확인**

Run: `python3 -m unittest tests.test_setup -v 2>&1 | tail -5`
Expected: 새 테스트들 FAIL

- [ ] **Step 3: 구현**

- `record`: `accepted`·`declined`에서 방법 id는 `decisions`에 적지 않는다(모르는 id 검사는 지금처럼 먼저 한다). `matched`의 방법은 `seen`에는 적고 `matched_shown`에는 넣지 않는다. 돌려주는 값은 지금처럼 상태 파일 경로.
- `guide_tools`, `guide`, `write_guide`(부모 폴더를 만들고 UTF-8로 쓴다, 끝에 줄바꿈 하나).
- `main`의 `record`: 순서가 중요하다. ① `load_state`로 이번 기록 전 상태를 읽는다. ② `guide(...)`로 글을 만든다(이번 `accepted`를 넘긴다). ③ `record(...)`(실패하면 `SetupError`로 멈추고 문서를 쓰지 않는다). ④ `write_guide`. ⑤ 출력.

- [ ] **Step 4: 통과 확인**

Run: `python3 -m unittest discover -s tests 2>&1 | tail -3`
Expected: `OK`

- [ ] **Step 5: 진짜 목록으로 한 번 그려 보기**

Run: `d=$(mktemp -d) && python3 plugins/toolkit/scripts/setup.py record --project "$d" --categories web --accepted superpowers,permission-template && cat "$d/.claude/toolkit-guide.md" | head -60`
Expected: 고른 도구 2개(권한 설정 틀의 까는 법은 `TEMPLATE_INSTALL`), 방법 칸이 분야별로 나오고 "시작:" 줄이 모두 있다. `plugins/toolkit/`이라는 글이 문서에 없다.

---

### Task 5: 세팅 안내문과 설명 글

**Files:**
- Modify: `plugins/toolkit/skills/setup/SKILL.md`
- Modify: `README.md`, `ARCHITECTURE.md`, `CLAUDE.md`
- Test: `tests/test_plugin_files.py`(고칠 것이 있으면), `claude plugin validate`

- [ ] **Step 1: `SKILL.md` 고치기** (Spec 4 그대로)

- 맨 위 `description`: "도구와 방법을 추천하고" → 깔 것을 고르게 하고 끝나면 방법까지 모은 안내 문서를 남긴다는 뜻으로.
- 2단계 "쓰는 것도 찾았어요": 그대로(방법은 `matches`에 안 나온다).
- 4단계: "그 아래 깔 것과 방법이 나뉘어 있다" → 깔 것만 있고 맨 아래 안내 문서 한 줄이 있다. `text`가 빈 글일 때의 안내 끝에, `method_count`가 0보다 크면 "깔 것 없이 쓰는 법 n개는 끝날 때 `.claude/toolkit-guide.md`에 모아 드려요"를 붙인다.
- 7단계: "방법(`method`)" 줄을 지운다.
- 8단계: `record`가 안내 문서도 쓴다. 출력의 `guide`, `tools`, `methods`를 마무리에서 쓴다. `--accepted`에 방법 id를 넣지 않는다.
- 9단계 "한 일": 안내 문서 경로와 "고른 도구 n개, 깔 것 없이 쓰는 법 m개를 모았어요. 한 번 열어 보세요." 문서를 커밋할지는 사용자가 정한다는 한 줄.

- [ ] **Step 2: `README.md`, `ARCHITECTURE.md`, `CLAUDE.md`**

- `README.md`: 세팅 흐름(화면 예시에서 "### 방법" 칸을 빼고 맨 아래 안내 줄, 4. 고르기에서 "방법" 줄 빼기, 5. 기록에 안내 문서), "깐 것은 어디까지 적용되나"의 직접 쓰는 것에 `.claude/toolkit-guide.md`(사람이 읽는 문서, 클로드의 일하는 방식은 바꾸지 않음, 깔렸는지는 적지 않아 커밋해도 됨), 지울 때 남는 것, 고친 기록 칸에 2026-12-08 한 줄.
- `ARCHITECTURE.md`: 흐름 그림의 "쓰기" 상자에 `toolkit-guide.md`, 207줄 차례 설명, 238줄 "방법 등" 표 줄, 남는 파일 표(313줄 근처)에 한 줄, 설명 파일 칸 설명에 `start`.
- `CLAUDE.md` "현재 상태"의 세팅 명령 줄: 화면은 깔 것만, 끝나면 안내 문서. 설명 파일에 `start`(시작하는 법) 칸이 있다는 것과 설계 문서 링크.

- [ ] **Step 3: 검사**

Run: `python3 -m unittest discover -s tests 2>&1 | tail -3 && python3 plugins/toolkit/scripts/catalog.py check && python3 plugins/toolkit/scripts/catalog.py index --check && claude plugin validate . && claude plugin validate plugins/toolkit`
Expected: 테스트 `OK`, 검사 문제 없음, 표가 같음, validate는 판 번호 경고만

---

### Task 6: 마무리 검토

- [ ] **Step 1: Fable 검토** (`CLAUDE.md`의 규칙)

새 서브에이전트를 `model: fable`로 띄운다(`fork` 아님). 바뀐 내용(`git diff`)과 목적(Spec 경로)만 주고 이쪽 결론은 알려 주지 않는다. 특히 58개 `start`가 본문과 맞는지 보게 한다.

- [ ] **Step 2: 지적 처리와 알리기**

지적은 고치거나, 고치지 않는 이유를 사용자에게 알린다. 다시 검토하지는 않는다. 그다음 사용자에게 커밋할지 묻는다(지금 `main`이므로 브랜치를 먼저 만든다).
