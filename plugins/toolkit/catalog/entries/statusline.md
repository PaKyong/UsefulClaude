---
id: statusline
name: 상태 줄 (/statusline으로 대화가 찬 정도 띄우기)
kind: method
categories: [claude-config]
verdict: try
evidence: official
summary: 터미널 맨 아래 한 줄에 지금 모델, 대화가 찬 정도, 비용, git 브랜치 같은 것을 늘 보이게 하는 기본 기능. /statusline 뒤에 보고 싶은 것을 말로 적으면 클로드가 설정까지 해 준다
start: `/statusline` 뒤에 보고 싶은 것을 말로 적는다. 예: `/statusline 모델 이름과 대화가 찬 정도를 막대로 보여 줘`
sources:
  - https://code.claude.com/docs/en/statusline.md
  - https://code.claude.com/docs/en/commands.md
  - https://daleseo.com/claude-code-statusline/
  - https://github.com/sirmalloc/ccstatusline
  - https://dev.classmethod.jp/articles/claudecode-ccstatusline/
checked: 2026-12-07
---

## 무엇인가

클로드 코드 화면 맨 아래에 내가 고른 정보를 한 줄로 띄워 두는 기본 기능이다. 깔 것이 없다.

```
/statusline 모델 이름과 대화가 찬 정도를 막대로 보여 줘
```

이렇게 치면 클로드가 `~/.claude/` 아래에 작은 스크립트 파일을 만들고 설정 파일(`~/.claude/settings.json`의 `statusLine` 항목)에 연결해 준다. 지우려면 `/statusline delete`.

동작 방식은 단순하다. 클로드 코드가 지금 세션의 정보를 스크립트에 넘겨주고, 스크립트가 찍어 낸 글자를 그대로 보여 준다. 내 컴퓨터에서만 돌고 AI를 부르지 않아서 사용량이 들지 않는다.

넘겨받아 띄울 수 있는 것(공식 문서):

- 지금 모델, 작업 폴더
- 대화가 찬 정도(퍼센트)
- 이번 세션의 비용과 걸린 시간
- 구독 요금제의 5시간·7일 한도를 얼마나 썼는지와 언제 초기화되는지
- 스크립트가 직접 알아내는 것: git 브랜치, 바뀐 파일 수 등

손으로 설정할 수도 있다. 스크립트 없이 한 줄 명령만 적어도 된다.

```json
{
  "statusLine": {
    "type": "command",
    "command": "jq -r '\"[\\(.model.display_name)] \\(.context_window.used_percentage // 0)% context\"'"
  }
}
```

두는 곳: 모든 프로젝트에서 보려면 `~/.claude/settings.json`, 한 프로젝트에서만 보려면 그 프로젝트의 설정 파일.

## 언제 쓰나

[대화를 언제 비우고 줄일지](session-context.md)를 눈으로 보고 정하고 싶을 때. `/context`나 `/usage`를 매번 치지 않아도 대화가 얼마나 찼는지, 한도를 얼마나 썼는지가 보인다. 세션을 여러 개 띄워 놓고 어느 창이 어느 브랜치인지 헷갈릴 때도 맞는다.

## 왜 이렇게 판단했나

**써 볼 만함.** 지금 써도 손해 볼 것이 없는 기본 기능이다. 다만 있으면 편한 것이지 일의 결과를 낫게 한다는 자료는 없다.

- 공식 문서가 자세하고, 실험 딱지가 없고, 사용량이 들지 않는다. 지우기도 쉽다.
- 한국어 글(Dale Seo, 2026년 3월)은 처음에는 `/statusline`으로 만드는 것이 가장 편하다고 하고, 글 끝에 자기가 실제로 쓰는 스크립트를 실었다.
- 띄워 둔 덕에 일이 나아졌다거나 사용량이 줄었다는 것을 잰 자료는 찾지 못했다. 그래서 추천 자리는 더 기본이 되는 것([CLAUDE.md](claude-md-writing.md), [대화 비우기](session-context.md))에 두었다.

## 조심할 점

- **스크립트는 자주 돈다.** 클로드가 답할 때마다 돈다. `git status`처럼 느린 명령을 넣으면 화면이 굼떠진다. 공식 문서에 결과를 잠깐 저장해 두고 다시 쓰는 예가 있다.
- **아무것도 안 보일 때**: 그 폴더를 아직 "믿는다"고 하지 않았거나, 스크립트가 오류로 끝났거나, 훅을 모두 끄는 설정(`disableAllHooks`)이 켜져 있는 경우다. 상태 줄도 셸 명령을 실행하는 것이라 훅과 같은 규칙을 따른다.
- **한도 정보는 구독 요금제에서만, 첫 응답이 온 뒤에야 넘어온다.** 그 전에는 값이 비어 있으므로 스크립트가 빈 값을 견디게 짜야 한다.
- Windows에서는 스크립트 경로를 `\`가 아니라 `/`로 적는다.
- 프로젝트 설정 파일에 넣어 커밋하면 저장소를 받은 사람이 그 폴더를 믿는다고 한 뒤에는 그 사람 컴퓨터에서도 같은 명령이 돈다. 개인 취향이니 `~/.claude/settings.json`에 두는 편이 낫다.

## 비슷한 것

- 기본 명령 `/context`, `/usage`: 같은 정보를 그때그때 불러서 본다. [대화 비우기와 줄이기](session-context.md) 참고.
- **ccstatusline**(커뮤니티 도구, 2026-12-07에 본 별 13.7k, MIT 라이선스): 화면에서 칸을 고르고 색을 정해 상태 줄을 꾸미는 도구다. 공식 문서도 커뮤니티 도구의 예로 이름을 든다. 일본 Classmethod의 글쓴이가 직접 깔아 보고 스크립트를 안 짜도 되는 점을 좋게 평했다. 깔기 전에 알 것(저장소 README 기준):
  - 기본으로 적어 주는 상태 줄 명령이 `npx -y ccstatusline@latest`다. 상태 줄이 다시 그려질 때마다 그때의 최신판을 받아 실행한다는 뜻이다. 판을 고정해서 한 번만 까는 방법도 README에 있다.
  - 한도 사용량을 보여 주려고 내 로그인 토큰을 읽어서 Anthropic의 사용량 API를 직접 부른다. `~/.claude.json`에서 계정 이메일도 읽는다.
  - 일부 칸(스킬 표시)을 쓰면 클로드 코드에 훅을 추가한다.
  - 기본 `/statusline`으로 모자랄 때에만, [깔기 전에 살펴보기](plugin-vetting.md) 순서를 거쳐서 쓴다.
- **ccusage**(커뮤니티 도구): Dale Seo의 글은 지금 상태가 아니라 날짜별·달별 사용량 흐름이 궁금할 때 쓰라고 소개한다. 저장소를 직접 읽지는 않았다.
