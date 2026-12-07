---
id: claude-ai-connectors
name: 일상 서비스 잇기 (claude.ai 커넥터와 원격 MCP)
kind: method
categories: [automation, docs]
verdict: watch
evidence: official
tried: 조사만 함
summary: 지메일, 구글 캘린더, 마이크로소프트 365, 슬랙, 노션 같은 서비스를 클로드에 연결해서 "어제 온 메일 요약해", "슬랙에 공지 올려" 같은 일을 시키는 기본 방법. claude.ai에서 한 번 연결하면 클로드 코드에서도 그대로 쓴다
sources:
  - https://code.claude.com/docs/en/mcp.md
  - https://claude.com/docs/connectors/overview.md
  - https://code.claude.com/docs/en/authentication.md
  - https://code.claude.com/docs/en/permissions.md
  - https://github.com/slackapi/slack-mcp-plugin
  - https://github.com/makenotion/claude-code-notion-plugin
  - https://dev.to/arshtechpro/claude-connectors-explained-how-to-give-claude-access-to-your-tools-471k
checked: 2026-12-07
---

## 무엇인가

클로드가 바깥 서비스를 읽고 쓰게 하는 연결을 커넥터(connector)라고 부른다. 속은 MCP 도구(클로드에게 새 도구를 붙이는 표준 방식)와 같다. 클로드 코드에서 일상 서비스를 잇는 길은 둘이다.

**1. claude.ai에서 연결하기 (가장 쉬움).** [claude.ai의 커넥터 화면](https://claude.ai/customize/connectors)에서 서비스를 골라 로그인하면, claude.ai 계정으로 로그인한 클로드 코드에도 자동으로 나타난다. `/mcp`를 열면 "claude.ai"라는 표시와 함께 보인다. Anthropic 문서에는 지메일, 구글 캘린더, 마이크로소프트 365가 Anthropic이 운영하는 커넥터로 나온다. 터미널에서 바로 추가하려면:

```bash
claude mcp add --web notion https://mcp.notion.com/mcp
```

(claude.ai 로그인 필요. Pro, Max, Ultra 요금제는 v2.1.330 이상, Team과 Enterprise는 v2.1.332 이상이어야 한다. 브라우저가 열리고 claude.ai에서 연결을 마친다.)

**2. 클로드 코드에 직접 추가하기.** 서비스가 원격 MCP 주소를 주면 이렇게 넣고 `/mcp`에서 로그인한다.

```bash
claude mcp add --transport http notion https://mcp.notion.com/mcp
```

`--scope user`면 모든 프로젝트에서, `--scope project`면 그 프로젝트의 `.mcp.json`에 적혀 같이 일하는 사람도 쓴다. 공식 플러그인 목록의 슬랙(`slack`)과 노션(`notion`) 플러그인도 각 회사의 원격 MCP 서버(`mcp.slack.com`, `mcp.notion.com`)에 연결한다. 다만 연결 설정만 있는 것은 아니다. 저장소 설명에 따르면 슬랙 플러그인에는 스킬 9개와 명령 5개(채널 요약, 공지 초안 등)가, 노션 플러그인에는 스킬 13개와 명령 10개(페이지 만들기, 데이터베이스 조회 등)가 함께 들어 있다. 연결만 원하면 위 명령으로 주소만 넣으면 된다.

**한 번 연결하면 화면 없이도 쓴다.** [화면 없이 돌리기](headless-scripts.md)와 합치면 "매일 아침 캘린더와 메일을 읽어 오늘 할 일을 정리해 파일로 남겨" 같은 일을 스크립트로 만들 수 있다. 다만 아래 로그인 조건을 본다.

## 언제 쓰나

- 코드 일 중에 슬랙 대화나 노션 문서를 찾아봐야 할 때: "이 기능 얘기한 슬랙 스레드 찾아서 결정 사항만 뽑아 줘"
- 반복되는 사무 일: 회의 기록을 노션에 옮기기, 일정 확인하기, 메일 초안 쓰기

## 왜 이렇게 판단했나

**지켜보기.** 일상 서비스를 잇는 기본 길이고 공식 문서가 자세하다. 그래도 바로 권하지 않는 이유가 있다.

- **실제로 써 본 기록을 찾지 못했다.** 검색에 나온 글은 공식 문서나 그것을 정리한 글이었다(arshtechpro 글도 직접 써 본 내용은 없다). 클로드 코드에서 지메일·캘린더 커넥터를 얼마나 잘 쓰는지 확인하지 못함.
- **쓰기 권한이 생길 수 있다.** 커넥터 안내 문서는 커넥터가 "정보를 찾고 나 대신 행동도 한다"고 적는다. 커넥터마다 어디까지 쓸 수 있는지(예: 지메일에서 메일을 보낼 수 있는지)는 서비스마다 달라서 하나하나 확인하지 못함.
- **바깥 글이 클로드에게 들어온다.** 공식 문서는 "바깥 내용을 가져오는 서버는 프롬프트 주입(글 속에 숨긴 지시로 클로드를 엉뚱하게 움직이게 하는 것) 위험이 있다"며 믿을 수 있는 서버만 연결하라고 적는다. 받은 메일은 남이 쓴 글이다.

연결 자체는 지우기 쉬우니, 읽기만 하는 일부터 써 보는 것을 권한다.

## 조심할 점

- **claude.ai 커넥터는 구독 로그인일 때만 불러온다.** `ANTHROPIC_API_KEY`, `apiKeyHelper`, 다른 회사 클라우드, 그리고 `claude setup-token`으로 만든 토큰(`CLAUDE_CODE_OAUTH_TOKEN`)으로 로그인했으면 나타나지 않는다. 그래서 예약 작업용 토큰으로 돌리는 스크립트에서는 claude.ai 커넥터를 못 쓴다. 이때는 2번 방법(직접 추가)으로 넣은 서버만 동작한다.
- **지메일·캘린더·마이크로소프트 365는 직접 추가가 안 된다.** 이 서비스들은 claude.ai에 등록된 주소로만 로그인을 받아서, `claude mcp add`로 넣으면 오류가 난다. claude.ai에서 연결해야 한다.
- **막을 도구는 클로드 코드의 권한 규칙으로 막는다.** claude.ai 화면에서 도구마다 "항상 허락 / 허락 필요 / 막기"를 고를 수 있지만, 이것은 claude.ai 안에서 쓰는 설정이다. 클로드 코드 문서는 조직(회사 관리자)이 정한 도구별 제한만 클로드 코드에서도 지킨다고 적고, 개인이 고른 설정이 넘어온다는 말은 없다. 그래서 클로드 코드에서는 권한 규칙(`/permissions`에서 도구 이름으로 "막기"나 "묻기"를 거는 설정)으로 보내기·지우기 같은 도구를 막거나 묻게 한다.
- **화면 없이 돌릴 때는 확인 없이 붙는다.** `claude -p`는 그 폴더 `.mcp.json`의 서버를 묻지 않고 연결한다.
- **프로젝트에서 안 쓰는 커넥터는 끈다.** claude.ai에서 연결한 커넥터는 모든 프로젝트에 나타난다. `/mcp`에서 끄면 그 프로젝트에서만 꺼진다.
- 서비스 쪽 요금은 따로다. 커넥터는 그 서비스의 내 계정으로 움직인다.

## 비슷한 것

- [Zapier MCP](zapier-mcp.md): 서비스마다 따로 연결하는 대신 Zapier 하나로 수천 개 앱을 잇는다. 대신 Zapier 사용량을 쓴다.
- [n8n-MCP](n8n-mcp.md): 클로드가 직접 매번 하지 않고, 반복 일을 n8n 자동화 흐름으로 만들어 두고 싶을 때.
- [채널](channels.md): 서비스 쪽에서 세션으로 메시지를 밀어 넣는 반대 방향의 연결.
- 브라우저로만 되는 일(로그인이 필요한 사이트 입력 등)은 [브라우저로 직접 확인하게 하기](browser-check.md)의 크롬 연결이 맞다.
