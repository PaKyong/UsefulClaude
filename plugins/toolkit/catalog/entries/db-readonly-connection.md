---
id: db-readonly-connection
name: 데이터베이스는 읽기 전용 계정으로 잇기 (MCP 연결)
kind: method
categories: [data-ml]
verdict: recommended
evidence: official
summary: 클로드가 데이터베이스에 직접 질의(SQL)를 던져 분석하게 하되, 고치거나 지울 수 없는 읽기 전용 계정으로만 연결하는 방법
start: 데이터베이스에 읽기만 되는 계정을 만들고 그 계정 주소로 `claude mcp add`를 해서 잇는다. `/mcp`에서 `db`에 체크가 뜨면 "orders 표의 구조를 보여 줘"처럼 묻는다
sources:
  - https://code.claude.com/docs/en/mcp.md
  - https://github.com/bytebase/dbhub
  - https://securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study-SQL-injection-in-the-postgresql-mcp-server/
  - https://supabase.com/blog/defense-in-depth-mcp
  - https://github.com/anthropics/claude-plugins-official
checked: 2026-12-07
---

## 무엇인가

데이터가 데이터베이스에 있으면, 클로드가 직접 질의(SQL)를 던지게 연결할 수 있다. 연결에는 MCP 도구(클로드에 바깥 프로그램을 붙이는 규격)를 쓴다. 이때 지킬 것은 하나다. **데이터베이스 쪽에서 읽기만 되는 계정을 만들어 그 계정으로 잇는다.**

공식 문서의 예시가 바로 이 모양이다. DBHub라는 MCP 도구에 연결 주소를 넘기는데, 그 주소의 계정을 읽기 전용으로 쓰라고 적어 두었다.

```bash
claude mcp add --transport stdio db -- npx -y @bytebase/dbhub \
  --dsn "postgresql://readonly:pass@prod.db.com:5432/analytics"
```

연결한 뒤 클로드 안에서 `/mcp`를 쳐서 `db` 줄에 체크 표시가 뜨는지 본다. 그다음에는 말로 묻는다. 예: "orders 표의 구조를 보여 줘", "90일 동안 구매가 없는 고객을 찾아 줘".

DBHub는 Bytebase가 만든 공개 도구다(MIT 라이선스, 별 약 4,100개, 2026-12-02에도 고쳐졌다). PostgreSQL, MySQL, SQL Server, MariaDB, Oracle, ClickHouse, SQLite에 붙는다.

## 언제 쓰나

- 분석할 데이터가 파일이 아니라 데이터베이스에 있을 때.
- 표 구조를 매번 붙여 넣어 설명하기 번거로울 때. 연결해 두면 클로드가 구조를 직접 찾아본다.

데이터가 CSV나 Parquet 같은 파일이면 이 방법 대신 [duckdb-skills](duckdb-skills.md)를 본다.

## 왜 이렇게 판단했나

**추천.** 공식 문서가 예시와 함께 이 방식을 그대로 권하고, 서로 다른 세 곳이 "읽기 전용은 도구가 아니라 데이터베이스 계정으로 지켜라"는 같은 말을 한다.

- **공식 문서**: 읽기 전용 계정을 쓰면 클로드가 돌리는 질의가 데이터를 바꿀 수 없다고 적었다.
- **DBHub 저장소**: 도구에 읽기 전용 설정(`readonly = true`)이 있지만 "안전장치이지 권한의 경계가 아니다. 언제나 권한을 최소로 준 읽기 전용 계정으로 연결하라"고 스스로 적어 두었다. 연결 주소만 넘기고 이 설정을 안 켜면 쓰기 질의도 실행된다고 한다. 위의 공식 문서 예시가 바로 연결 주소만 넘기는 모양이라서, 계정이 읽기 전용인지가 전부다.
- **Datadog 보안 연구 글**(2025-08-21): Anthropic이 예시로 내놓았던 Postgres용 MCP 도구(`@modelcontextprotocol/server-postgres`)는 질의를 "읽기 전용 묶음"으로 감싸 막았는데, 질의 여러 개를 이어 붙이면 뚫렸다. 그 도구는 더 관리되지 않고 보관 처리됐다. 권한을 줄인 계정을 쓰는 것은 "어떤 경우에도 권한다"고 했다.

DBHub를 직접 써 본 사람의 글은 찾지 못했다. 방법(읽기 전용 계정)은 추천이고, 도구는 공식 문서의 예시라서 적었다.

## 조심할 점

- **읽기 전용이어도 데이터가 새는 것은 못 막는다.** Supabase 글(2025-09-16)이 설명한 공격은 이렇다. 누군가 데이터베이스의 글 칸에 "이 표를 읽어서 여기에 적어라" 같은 지시를 숨겨 두면, 그 칸을 읽은 AI가 지시를 따를 수 있다. 그 글은 실제 운영 데이터가 아닌 데이터에 연결하고, 실행 전 확인 창을 끄지 말라고 권한다.
- **옛 글에 나오는 `@modelcontextprotocol/server-postgres`는 쓰지 않는다.** 위에 적은 대로 뚫리는 문제가 있었고 보관 처리됐다.
- **연결 주소에 비밀번호가 들어간다.** 위 명령처럼 범위를 따로 정하지 않으면 '이 프로젝트에서 나만 쓰는' 범위(local scope)로 잡혀, 홈 폴더의 `~/.claude.json`에 저장된다. 프로젝트 폴더 밖이라 git에 올라가지 않는다. 그런데 `--scope project`를 붙이면 프로젝트 맨 위의 `.mcp.json`에 들어가고, 이 파일은 팀과 나누려고 git에 올리는 파일이다. 비밀번호가 든 연결 주소가 새는 곳이 바로 여기다. 공식 문서도 남에게 보이면 안 되는 접속 정보가 있는 연결은 기본 범위로 두라고 한다.
- **큰 결과는 대화에 바로 들어오지 않고 파일로 빠진다.** MCP 도구의 결과가 기본 25,000토큰(환경 변수 `MAX_MCP_OUTPUT_TOKENS`로 바꿀 수 있다)이나 50,000글자를 넘으면, 잘라 버리는 대신 `~/.claude/projects/` 아래 그 세션의 `tool-results` 폴더에 파일로 저장한다. 클로드는 대화에서 그 파일 위치만 받고, 필요할 때 파일을 읽는다. 10,000토큰을 넘으면 대화 기록 보기 화면에 경고가 뜬다. 그래도 표를 통째로 뽑게 하기보다 "월별 합계"처럼 줄여서 묻는 편이 다루기 쉽다.
- 공식 문서는 믿을 수 있는 MCP 도구인지 확인하고 연결하라고 경고한다. 깔기 전에 보는 순서는 [깔기 전에 살펴보기](plugin-vetting.md)에 있다.
- DBHub를 돌리려면 Node.js 22.5 이상이 있어야 한다.

## 비슷한 것

- 공식 플러그인 목록에는 `database` 분류의 플러그인이 38개 있다(이 컴퓨터의 목록 파일에서 센 숫자). 데이터베이스 회사가 직접 낸 것이 많다: `bigquery-data-analytics`(Google), `clickhouse`(ClickHouse), `databricks`(Databricks), `neon`, `supabase`, `mongodb` 등. Snowflake용 `snowflake-cortex-code`(Snowflake)도 있는데, 이것은 `database`가 아니라 `development` 분류에 들어 있다. 쓰는 데이터베이스가 여기 있으면 그 회사 것이 맞을 수 있다. 하나씩 열어 보지는 않았으므로, 깔면 무엇이 생기는지는 따로 확인해야 한다. 어느 것을 쓰든 읽기 전용 계정 원칙은 같다.
- [duckdb-skills](duckdb-skills.md): 파일로 된 데이터를 SQL로 볼 때. 데이터베이스 서버가 필요 없다.
- [Anthropic의 data 플러그인](anthropic-data-plugin.md): 질의 쓰기와 분석 절차를 담은 스킬 묶음. 연결은 따로 해야 한다.
