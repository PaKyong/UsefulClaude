# 세팅 목록 고치기와 "써 볼 만함" 등급 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 판단에 "써 볼 만함"(`try`)을 더하고, `/toolkit:setup`이 깔 것과 방법을 나눠 지켜보기까지 이름을 한 화면에 보여 주게 한다.

**Architecture:** 등급 값과 차례는 `catalog.py` 한 곳(`VERDICTS`, `VERDICT_RANK`)에 두고 나머지 스크립트가 따라 쓴다. `setup.py`는 지금처럼 분야별 자료를 만든 뒤, 새 함수 `render`가 사람에게 보일 목록 글과 번호표를 만들어 내놓는다. 클로드는 그 글을 그대로 옮긴다.

**Tech Stack:** 파이썬 3 기본 기능만, `unittest`.

**Spec:** [docs/superpowers/specs/2026-12-08-setup-try-grade-design.md](../specs/2026-12-08-setup-try-grade-design.md)

## Global Constraints

- 판단 값과 이름: `recommended` 추천, `try` 써 볼 만함, `watch` 지켜보기, `rejected` 비추천. 차례도 이대로.
- 한 곳 근거(`evidence: single`)는 추천만 막는다. `try`는 받는다.
- 분야마다 12개, 추천 3개 한도는 그대로. 써 볼 만함은 한도 없음.
- `name` 60자, `summary` 160자 한도 그대로.
- `setup.py recommend` 출력은 분야가 다 찬 목록으로 모든 분야를 골라도 3만 자 아래.
- 다시 나누기는 새로 조사하지 않는다. `checked` 날짜를 바꾸지 않는다.
- 글은 쉬운 한국어로 쓴다(`~/.claude/CLAUDE.md`).
- 커밋은 하지 않는다. 다 끝난 뒤 사용자에게 묻는다(지금 `main`이므로 커밋한다면 브랜치를 먼저 만든다).

## Review Focus

- 예전 지난 선택 파일(`seen`에 `watch`만 있는 것): 지금 `try`가 된 것은 "(새로 올라감)"으로 다시 물어야 하고, `seen`에 모르는 값이 있어도 멈추지 않아야 한다. → Task 2 `test_upgrade_by_grade`
- 물을 것은 없는데 깔린 것만 있는 경우: `text`는 빈 글이고 `installed`에는 id가 남아야 기록 단계가 설치됨을 적는다. → Task 2 `test_nothing_to_ask_gives_empty_text`
- `전부`로 다시 본 "(지난번에 고름)" 항목은 안 골라도 거절로 바뀌면 안 된다. → Task 2 `test_declinable`
- 써 볼 만함이 아주 많은 목록: 출력이 넘치지 않고, 번호가 끊기지 않아야 한다. → Task 2 `test_long_text_shows_try_as_names`, `test_recommend_output_fits_at_full_caps`
- 옛 플러그인으로 이 저장소에서 `/toolkit:ask`를 돌리면 멈춘다: 고치지 않고 README에 한 줄 안내한다. → Task 4

---

### Task 1: 등급 `try`를 스크립트와 쓰는 법 글에 넣기

**Files:**
- Modify: `plugins/toolkit/scripts/catalog.py` (`VERDICTS`, 새 `VERDICT_RANK`, 한 곳 근거 오류 문구)
- Modify: `plugins/toolkit/scripts/research.py:53` (자기 `VERDICT_RANK`를 지우고 `catalog.VERDICT_RANK`를 쓴다)
- Modify: `plugins/toolkit/catalog/WRITING.md`, `plugins/toolkit/catalog/RESEARCH.md`, `.claude/skills/research/SKILL.md`, `plugins/toolkit/skills/ask/SKILL.md`
- Test: `tests/test_catalog.py`, `tests/test_research.py`, `tests/test_ask.py`

**Interfaces:**
- Produces: `catalog.VERDICTS = {"recommended": "추천", "try": "써 볼 만함", "watch": "지켜보기", "rejected": "비추천"}` (이 차례), `catalog.VERDICT_RANK = {"rejected": 0, "watch": 1, "try": 2, "recommended": 3}`. `ask.VERDICT_ORDER`는 `tuple(catalog.VERDICTS)`라 따로 고치지 않는다.

- [ ] **Step 1: 실패하는 테스트 쓰기**

`tests/test_catalog.py`:
```python
def test_try_with_single_source_evidence_is_ok(self):   # ValidateEntryTest
    self.assertEqual(validate_entry(good(verdict="try", evidence="single"), IDS), [])
```
`test_order_is_recommended_watch_rejected_then_name`을 `test_order_is_recommended_try_watch_rejected_then_name`으로 바꾸고 `good(id="e-try", name="e", verdict="try")`를 더해, 기대 차례를 `("a-rec", "b-rec", "e-try", "c-watch", "d-rejected")`로 한다. 이름 차례보다 등급 차례가 먼저임을 보이려고 이름을 "e"로 둔다.

`tests/test_research.py` (`_used_warning`을 import에 더한다):
```python
def test_used_warning_counts_try_to_watch_as_lowering(self):
    tried = "써 봄 (2026-12-01)"
    old = {"verdict": "try", "tried": tried}
    self.assertIn("판단을 낮췄다", _used_warning(old, {"verdict": "watch", "tried": tried}))
    self.assertEqual(_used_warning(old, {"verdict": "recommended", "tried": tried}), "")
    self.assertIn("판단을 낮췄다", _used_warning({"verdict": "recommended", "tried": tried}, {"verdict": "try", "tried": tried}))
```

`tests/test_ask.py` (`ListTest`):
```python
def test_list_puts_try_between_recommended_and_watch(self):
    entries = [entry("w", categories=["docs"]), entry("t", categories=["docs"], verdict="try"),
               entry("r", categories=["docs"], verdict="recommended")]
    self.assertEqual([e["id"] for e in list_entries(entries, CATEGORIES, ["docs"])], ["r", "t", "w"])
```

- [ ] **Step 2: 돌려서 실패하는지 본다**

Run: `python3 -m unittest tests.test_catalog tests.test_research tests.test_ask`
Expected: 위 세 테스트가 FAIL (`verdict에 쓸 수 없는 값: try`, `ValueError: tuple.index(x)` 등)

- [ ] **Step 3: `catalog.py`, `research.py` 고치기**

`VERDICTS`, `VERDICT_RANK`를 위 Interfaces대로 둔다. 한 곳 근거 오류 문구의 괄호를 "(verdict를 try나 watch로 하거나 출처를 더 찾는다)"로 바꾼다. `research.py`는 `VERDICT_RANK` 정의를 지우고 쓰는 곳을 `catalog.VERDICT_RANK`로 바꾼다.

- [ ] **Step 4: 돌려서 통과하는지 본다**

Run: `python3 -m unittest discover -s tests`
Expected: 모두 OK

- [ ] **Step 5: 쓰는 법 글 고치기**

- `WRITING.md`
  - `verdict` 줄: `recommended`(추천) `try`(써 볼 만함) `watch`(지켜보기) `rejected`(비추천)
  - "판단 세 가지" → "판단 네 가지". 써 볼 만함과 지켜보기의 뜻은 설계 문서 "1. 등급 > 기준"의 글을 그대로 옮긴다(기준 네 개, 돈 기준과 조건 적는 법 포함).
  - "규칙"의 "한 곳에서만 본 것은 추천으로 올리지 않는다. `watch`에 둔다" → "`try`나 `watch`에 둔다".
  - "왜 이렇게 판단했나" 설명에 "첫 줄은 `**추천.**`, `**써 볼 만함.**`처럼 판단으로 시작한다"를 더한다.
  - `name` 줄: "60자까지. 영어 이름뿐이면 괄호로 무엇인지 쉬운 말 풀이를 붙인다. 예: `OpenSpec (기능마다 요구 문서를 먼저 쓰는 도구)`"
- `RESEARCH.md`: 74줄 근처 "한 곳에서만 본 것은 추천하지 않는다" 뒤에 "써 볼 만함과 지켜보기는 WRITING.md의 기준으로 가른다"를 더한다. 143줄 4번에 "써 볼 만함인데 본문에 나쁜 평이나 막는 법 없는 위험이 적혀 있지 않은가"를 더한다.
- `.claude/skills/research/SKILL.md:110`: "추천 자리만 찼으면 새것은 지켜보기(`watch`)로 넣는다" → "추천 자리만 찼으면 새것은 써 볼 만함(`try`)이나 지켜보기(`watch`) 중 기준에 맞는 쪽으로 넣는다".
- `plugins/toolkit/skills/ask/SKILL.md:88`: "추천(권할 만하다), 써 볼 만함(만든 곳이 확실하고 탈이 적은데 써 본 글이 아직 없다), 지켜보기(아직 이르거나 걸리는 것이 있다), 비추천(권하지 않는다) 중 무엇이고 왜인지."

- [ ] **Step 6: 검사 돌리기**

Run: `python3 plugins/toolkit/scripts/catalog.py check && claude plugin validate plugins/toolkit`
Expected: `설명 파일 101개, 문제 없음`, validate 통과(판 번호 경고는 그대로)

---

### Task 2: 세팅 목록을 스크립트가 그리게 하기

**Files:**
- Modify: `plugins/toolkit/scripts/setup.py` (`_status`, `_item`, `build_recommendations`, 새 `render`, `main`; `expand_watch`와 `--expand` 지우기, 맨 위 설명 글)
- Modify: `plugins/toolkit/skills/setup/SKILL.md` (3~6, 8단계)
- Test: `tests/test_setup.py`

**Interfaces:**
- Consumes: `catalog.VERDICTS`, `catalog.VERDICT_RANK` (Task 1)
- Produces:
  - `build_recommendations(entries, categories, chosen, state, installed, show_all) -> dict` (`full_watch` 인자 없음). 분야마다 `{"id", "name", "group", "recommended": [...], "try": [...], "watch": [...]}`. 항목은 모두 같은 꼴 `{"id", "name", "kind", "verdict", "summary", "installed", "status", "ask"}`.
  - `render(result: dict) -> dict` → `{"text": str, "numbers": list[str], "declinable": list[str], "installed": list[str]}`
  - `recommend` 출력: `{"previous_categories", "chosen", "warnings", "text", "numbers", "declinable", "installed"}` (`categories` 칸은 내보내지 않는다)

**그리는 규칙 (`render`):**
- 두 묶음. 먼저 `### 깔 것 (플러그인·스킬·MCP 도구)`(`kind != "method"`), 다음 `### 방법 (깔 것 없이 따라 하기)`(`kind == "method"`). 묶음 안의 분야 차례는 `result["categories"]` 그대로.
- 분야 머리는 `**<분야 이름>**`. 분야 덩어리 사이와 묶음 머리 뒤에는 빈 줄.
- 분야 안: `ask`가 참인 추천, 써 볼 만함, 지켜보기 차례(각 무리 안은 `build_recommendations`가 정한 이름 차례). 번호는 1부터 전체에 이어서, 보이는 차례대로.
  - 추천·써 볼 만함 한 줄: `- **{n}** {등급 이름} · {name} — {summary}{붙는 말}`
  - 지켜보기 한 줄에 모으기: `- 지켜보기: **{n}** {name}{붙는 말} · **{n+1}** {name}{붙는 말}`
  - 깔 것 묶음의 분야마다, `status == "installed"`인 것은 번호 없이 `- 설치됨: {name}, {name}` 한 줄(지켜보기 줄 다음).
- 붙는 말: `upgraded` " (새로 올라감)", `pending` " (지난번에 골랐는데 아직 안 깔림)", `accepted` " (지난번에 고름)", `declined` " (지난번에 거절함)". 그 밖에는 없음.
- 보일 줄이 없는 분야와 묶음은 머리도 쓰지 않는다.
- 줄이기: 다 그린 `text`가 `TEXT_LIMIT = 18000`자를 넘으면, 써 볼 만함도 지켜보기처럼 한 줄에 모아 `- 써 볼 만함: **{n}** {name}{붙는 말} · …`로 다시 그린다(번호는 같다). 추천은 늘 한 줄씩.
- `numbers`: 번호 차례의 id. `numbers`가 비면 `text`는 `""`.
- `declinable`: 번호를 받은 것 중 등급이 추천·써 볼 만함이거나 `status == "pending"`인 것. 단 `status == "accepted"`는 뺀다.
- `installed`: 설치됨 줄에 쓴 id(물을 것이 없어 `text`가 빈 글이어도 채운다).

**상태 (`_status`):** "올라감"은 `before`가 `VERDICT_RANK`에 있는 값이고 `VERDICT_RANK[before] < VERDICT_RANK[지금 verdict]`일 때. 나머지 차례(설치됨 → 아직 안 깔림 → 고름 → 올라감 → 거절함 → 새것 → 봤음)는 그대로.

- [ ] **Step 1: 실패하는 테스트 쓰기**

도우미: `items()`는 `c["recommended"] + c["try"] + c["watch"]`로 바꾼다. 지운다: `test_watch_items_are_short_except_pending`, `test_full_watch_keeps_long_items`, `test_expand_*` 세 개. `full_catalog(folder, rest="watch")`로 인자를 더해 4번째부터의 등급을 고를 수 있게 한다.

`RecommendTest`에 더할 것:
```python
def test_try_separated_and_items_same_shape(self):
    entries = [entry("r", ["docs"]), entry("t", ["docs"], "try"), entry("w", ["docs"], "watch")]
    [docs] = [c for c in self.build(entries)["categories"] if c["id"] == "docs"]
    self.assertEqual([[i["id"] for i in docs[k]] for k in ("recommended", "try", "watch")], [["r"], ["t"], ["w"]])
    for item in docs["recommended"] + docs["try"] + docs["watch"]:
        self.assertEqual(set(item), {"id", "name", "kind", "verdict", "summary", "installed", "status", "ask"})

def test_upgrade_by_grade(self):
    state = empty_state()
    state["seen"] = {"a": "watch", "b": "try", "c": "try", "d": "recommended", "e": "모르는값"}
    entries = [entry("a", ["docs"], "try"), entry("b", ["docs"]), entry("c", ["docs"], "try"),
               entry("d", ["docs"], "try"), entry("e", ["docs"], "try")]
    found = by_id(self.build(entries, state=state))
    self.assertEqual({k: (v["status"], v["ask"]) for k, v in found.items()}, {
        "a": ("upgraded", True), "b": ("upgraded", True), "c": ("seen", False),
        "d": ("seen", False), "e": ("seen", False)})
```

새 `RenderTest` (`build_recommendations` 결과를 `setup.render`에 넣는다, 분야는 `docs`만 골라 공통 분야는 비게 둔다):
```python
def test_tools_then_methods_with_continuous_numbers(self):
    view = self.view([plugin("p", ["planning"]), entry("m", ["docs"]), plugin("q", ["docs"])])
    text = view["text"]
    # "MCP"에도 P·M이 들어 있으므로 이름은 줄 모양(" Q — ")으로 찾는다
    order = [text.index(s) for s in ("### 깔 것 (플러그인·스킬·MCP 도구)", " Q — ", " P — ",
                                     "### 방법 (깔 것 없이 따라 하기)", " M — ")]
    self.assertEqual(order, sorted(order))                     # 분야 차례: docs 다음 planning
    self.assertEqual(view["numbers"], ["q", "p", "m"])

def test_lines_for_each_grade(self):
    view = self.view([entry("r", ["docs"]), entry("t", ["docs"], "try"),
                      entry("w1", ["docs"], "watch"), entry("w2", ["docs"], "watch")])
    lines = view["text"].splitlines()
    self.assertIn("**문서·콘텐츠**", lines)
    self.assertIn("- **1** 추천 · R — r 설명", lines)
    self.assertIn("- **2** 써 볼 만함 · T — t 설명", lines)
    self.assertIn("- 지켜보기: **3** W1 · **4** W2", lines)

def test_installed_line_not_numbered(self):
    view = self.view([plugin("i", ["docs"]), plugin("p", ["docs"])], installed={"i@market"})
    self.assertIn("- 설치됨: I", view["text"].splitlines())
    self.assertEqual((view["numbers"], view["installed"]), (["p"], ["i"]))

def test_declinable(self):
    state = empty_state()
    state["decisions"] = {"pw": "accepted", "acc": "accepted"}
    state["seen"] = {"pw": "watch", "acc": "recommended"}
    entries = [entry("r", ["docs"]), entry("t", ["docs"], "try"), entry("w", ["docs"], "watch"),
               plugin("pw", ["docs"], "watch"), entry("acc", ["docs"])]
    view = self.view(entries, state=state, installed=set(), show_all=True)
    self.assertEqual(sorted(view["declinable"]), ["pw", "r", "t"])

def test_notes(self):
    state = empty_state()
    state["decisions"] = {"a": "accepted", "d": "declined", "p": "accepted"}
    state["seen"] = {"a": "recommended", "d": "recommended", "p": "recommended", "u": "watch"}
    entries = [entry("a", ["docs"]), entry("d", ["docs"]), plugin("p", ["docs"]), entry("u", ["docs"], "try")]
    text = self.view(entries, state=state, installed=set(), show_all=True)["text"]
    for name, note in (("A", "(지난번에 고름)"), ("D", "(지난번에 거절함)"),
                       ("P", "(지난번에 골랐는데 아직 안 깔림)"), ("U", "(새로 올라감)")):
        [line] = [l for l in text.splitlines() if f" {name} — " in l]
        self.assertTrue(line.endswith(note), line)

def test_nothing_to_ask_gives_empty_text(self):
    state = empty_state()
    state["seen"] = {"a": "recommended"}
    view = self.view([entry("a", ["docs"]), plugin("i", ["docs"])], state=state, installed={"i@market"})
    self.assertEqual((view["text"], view["numbers"], view["installed"]), ("", [], ["i"]))

def test_long_text_shows_try_as_names(self):
    # full_catalog(rest="try")를 catalog._load로 읽어 모든 프로젝트 분야를 고른다
    view = ...
    self.assertIn("- 써 볼 만함: **", view["text"])
    self.assertNotIn("써 볼 만함 · ", view["text"])
    self.assertEqual(len(view["numbers"]), 12 * len(CATEGORIES))
    self.assertEqual(len(set(view["numbers"])), len(view["numbers"]))
```
`self.view(entries, chosen=("docs",), state=None, installed=None, show_all=False)`는 `render(build_recommendations(...))`를 돌려주는 도우미다.

`CommandLineTest`에서 고칠 것:
- `test_recommend_cli_uses_saved_categories`: 출력 칸이 정확히 `{"previous_categories", "chosen", "warnings", "text", "numbers", "declinable", "installed"}`인지도 본다.
- `test_recommend_warns_when_installed_check_fails`: `categories` 대신 `chosen == []`와 경고 한 개를 본다.
- `test_recommend_output_for_all_categories_fits`: 실제 목록으로 3만 자 아래만 본다.
- `test_recommend_output_fits_at_full_caps`: `full_catalog(folder, rest="try")`로 3만 자 아래이고 `len(numbers) == 12 * len(CATEGORIES)`. `--expand` 부분은 지운다.

- [ ] **Step 2: 돌려서 실패하는지 본다**

Run: `python3 -m unittest tests.test_setup`
Expected: 새 테스트들이 FAIL (`KeyError: 'try'`, `AttributeError: module 'setup' has no attribute 'render'` 등)

- [ ] **Step 3: `setup.py` 고치기**

위 Interfaces와 "그리는 규칙", "상태"대로. `_item`은 짧은 꼴을 없애고 한 꼴만 만든다. `expand_watch`, `--expand`, `full_watch`를 지운다. 맨 위 설명 글의 recommend 줄을 "고른 분야와 공통 분야의 목록 글과 번호표를 JSON으로 찍는다(읽기만 함)"로 바꾼다.

- [ ] **Step 4: 돌려서 통과하는지 본다**

Run: `python3 -m unittest discover -s tests`
Expected: 모두 OK

- [ ] **Step 5: `SKILL.md` 고치기**

- 4단계 "보여 주기": JSON의 `text`를 고치지 말고 그대로 옮긴다(코드 칸에 넣지 않는다). 지금의 `ask`/`status`/`installed` 설명과 그리기 규칙, 화면 예시는 지운다. `text`가 빈 글이면 "새로 물을 것이 없어요. 지난번에 고르거나 거절한 것까지 다시 보려면 `/toolkit:setup 전부`"를 알리고 8단계로 간다.
- 5단계 "자세히": "자세히 볼 번호가 있나요?"만 묻는다. 번호 n의 id는 `numbers[n-1]`. 설명 파일 읽기와 옮기는 법은 지금 그대로. 분야 펼치기 문단과 `--expand` 명령은 지운다.
- 6단계 "고르기": 고른 번호를 `numbers`로 id로 바꿔 `details`에 넣는다.
- 8단계 "기록": `--accepted`는 고른 id와 `installed`, `--declined`는 `declinable` 중 고르지 않은 것. 지금의 "번호 없이 개수로만 보인 지켜보기", "(지난번에 고름)" 설명은 지운다(스크립트가 이미 가렸다).
- 9단계 "건너뛴 것": "펼쳐 보지 않은 지켜보기"를 지우고 "고르지 않은 것은 다음에 `/toolkit:setup 전부`로 다시 볼 수 있다"만 남긴다.

- [ ] **Step 6: 실제 목록으로 돌려 보기**

Run: `python3 plugins/toolkit/scripts/setup.py recommend --project "$(mktemp -d)" --categories web --no-installed-check | python3 -c "import json,sys; print(json.load(sys.stdin)['text'])"`
Expected: 깔 것 묶음에 웹 서비스부터 분야가 나오고, 지켜보기 줄에 이름과 번호가 보이며, 방법 묶음이 뒤에 온다. 그다음 `claude plugin validate plugins/toolkit` 통과.

---

### Task 3: 지켜보기 62개 다시 나누기와 이름 풀이

**Files:**
- Modify: `plugins/toolkit/catalog/entries/*.md` (지금 `verdict: watch`인 62개 중 올리는 것, 영어 이름뿐인 15개)
- Modify: `plugins/toolkit/catalog/README.md` (`catalog.py index`로 다시 만든다)

**Interfaces:**
- Consumes: WRITING.md의 기준 (Task 1). 초안: `/tmp/claude-1000/s/719809052455/scratchpad/regrade-draft.md`

- [ ] **Step 1: 나누기 표 만들기**

62개마다 "왜 이렇게 판단했나"와 "조심할 점"만 읽고 기준 네 개에 맞춰 `try`/`watch`를 정한다. 표: id, 이름, 종류, 새 등급, 한 줄 이유(써 볼 만함이면 조건 포함, 지켜보기면 걸리는 기준 번호). 초안과 다르게 정한 것은 표시한다.

- [ ] **Step 2: 사용자에게 표를 보여 주고 확인받는다**

확인 전에는 설명 파일을 고치지 않는다. 사용자가 바꾸라고 한 것은 표에 반영한다.

- [ ] **Step 3: 올리는 설명 파일 고치기**

- `verdict: watch` → `verdict: try`
- "## 왜 이렇게 판단했나" 첫 줄 `**지켜보기.** …`를 `**써 볼 만함.** <왜 써 볼 만한지>. <무엇이 아직 걸리는지>`로. 조건이 있으면 "○○를 쓴다면" 꼴로 넣는다.
- 본문에서 새 등급과 어긋나는 말("그래서 지켜보기에 뒀다" 등)만 맞춘다. 사실 내용과 `checked`는 그대로.

- [ ] **Step 4: 이름 풀이 붙이기**

15개: bmad-method, openspec, spec-kit, tdd-guard, promptfoo, duckdb-skills, feature-dev, vercel-plugin, frontend-design, security-guidance, superpowers, code-simplifier, commit-commands, ralph-loop, hookify. 각 파일의 "무엇인가"에서 뜻을 따와 `이름 (쉬운 말 풀이)` 꼴로, 60자 안으로. 본문 다른 곳의 이름은 바꾸지 않는다.

- [ ] **Step 5: 검사와 표**

Run: `python3 plugins/toolkit/scripts/catalog.py check && python3 plugins/toolkit/scripts/catalog.py index && python3 plugins/toolkit/scripts/catalog.py index --check`
Expected: `문제 없음`, `표가 설명 파일과 같다`

Run: `grep -l '^verdict: try' plugins/toolkit/catalog/entries/*.md | xargs grep -L '^\*\*써 볼 만함\.\*\*'`
Expected: 출력 없음 (올린 것은 모두 첫 줄이 맞다)

---

### Task 4: README·CLAUDE.md 맞추고 전체 검사

**Files:**
- Modify: `README.md` (22줄 개수, 26~28줄 판단 표, 49~50줄 표 예시의 등급, 115~140줄 세팅 화면 예시와 설명, 업데이트 안내 근처 한 줄)
- Modify: `CLAUDE.md` ("현재 상태"의 개수)

- [ ] **Step 1: README 고치기**

- 개수: `python3 -c` 등으로 센 실제 숫자(2026-12-08 기준, 추천·써 볼 만함·지켜보기·비추천).
- 판단 표에 `| 써 볼 만함 | 만든 곳이 확실하고 깔아도 탈이 적은데, 써 본 사람의 글이 아직 없다 |`를 추천 다음에 넣고, 지켜보기 뜻을 "쓸 만해 보이지만 걸리는 것이 있다(평이 엇갈림, 위험, 겹침, 실험 단계 등)"로.
- 표 예시(49~50줄)는 `catalog/README.md`의 해당 줄과 같게.
- 세팅 화면 예시: Task 2 Step 6에서 데이터 분석으로 돌린 실제 `text`의 일부를 옮긴다. 설명 줄은 "추천과 써 볼 만함은 한 줄 설명까지, 지켜보기는 이름만 한 줄에 모아 보인다. 모두 번호가 붙고, 번호를 고르면 자세히 볼 수 있다", "깔 것과 방법을 나눠 보인다", "이미 깔린 것은 '설치됨'에 모으고 다시 묻지 않는다".
- 다시 물을 것: "지켜보기에서 추천으로 바뀐 것" → "등급이 올라간 것(지켜보기 → 써 볼 만함 → 추천)".
- 업데이트 안내 근처: "목록의 판단 칸이 바뀐 뒤에는 플러그인을 업데이트해야 이 저장소 안에서 `/toolkit:ask`가 돈다(옛 플러그인은 새 값을 몰라 멈춘다)."

- [ ] **Step 2: CLAUDE.md "현재 상태"의 개수 고치기**

"목록에 설명 파일 101개: 추천 34, 지켜보기 62, 비추천 5" → 실제 숫자로, 써 볼 만함 포함.

- [ ] **Step 3: 전체 검사**

Run: `python3 plugins/toolkit/scripts/catalog.py check && python3 plugins/toolkit/scripts/catalog.py index --check && python3 -m unittest discover -s tests && claude plugin validate . && claude plugin validate plugins/toolkit`
Expected: 모두 통과(판 번호 경고만)

---

### Task 5: Fable 검토

- [ ] **Step 1:** Agent 도구로 새 서브에이전트를 `model: fable`로 띄운다(`fork` 아님). 바뀐 파일 목록(`git status`, `git diff --stat`)과 목적(설계 문서 경로)만 주고, 작업한 쪽의 판단은 알려 주지 않는다. 바뀐 코드·글·설명 파일을 읽고 틀린 곳, 설계와 어긋난 곳, 등급 기준과 맞지 않는 다시 나누기를 짚게 한다.
- [ ] **Step 2:** 지적을 고치거나, 고치지 않는 이유를 사용자에게 알린다. 고친 것은 다시 검토하지 않고 무엇을 고쳤는지만 알린다.
- [ ] **Step 3:** 사용자에게 커밋할지 묻는다.
