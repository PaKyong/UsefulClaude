---
id: security-guidance
name: security-guidance (고칠 때마다 보안 문제 살펴보기)
kind: plugin
categories: [security]
verdict: recommended
evidence: official
summary: 클로드가 코드를 고칠 때마다 보안 문제가 없는지 자동으로 살펴서 알려 주는 플러그인
start: 따로 할 것은 없다. 클로드가 파일을 고칠 때, 답을 마칠 때, 커밋이나 푸시를 할 때 저절로 보안 문제를 살펴 알려 준다. git 저장소와 Python 3.8 이상이 있어야 돈다
install: claude plugin install security-guidance@claude-plugins-official
grants: 자동 실행 규칙(훅) 네 개가 생긴다. 파일을 고칠 때, 답을 마칠 때, 클로드가 커밋이나 푸시를 할 때 돈다. 답을 마칠 때와 커밋할 때는 AI를 추가로 불러서 사용량이 더 든다
scope: user
sources:
  - https://code.claude.com/docs/en/security-guidance.md
  - https://github.com/anthropics/claude-plugins-official/tree/main/plugins/security-guidance
  - https://dev.to/bishal_cpgn/a-practical-guide-to-claude-codes-security-guidance-plugin-33d8
  - https://www.helpnetsecurity.com/?p=372139
  - https://github.com/anthropics/claude-plugins-official/pull/7287
  - https://code.claude.com/docs/en/plugins/install.md
checked: 2026-12-07
---

## 무엇인가

Anthropic이 만든 보안 점검 플러그인이다. 부르지 않아도 알아서 돈다는 점이 다른 검토 도구와 다르다. 세 단계로 본다.

1. **파일을 고칠 때**: 위험한 코드 모양 약 25가지를 찾아 경고한다. 예를 들면 사용자가 입력한 글을 그대로 명령으로 실행하는 코드다. 정해진 모양을 찾는 것이라 빠르고 비용이 안 든다.
2. **클로드가 답을 마칠 때**: 이번에 바뀐 내용 전체를 AI가 한 번 더 읽고 보안 문제를 찾는다.
3. **클로드가 커밋하거나 푸시할 때**: 에이전트가 더 꼼꼼히 본다.

찾은 문제는 클로드에게 전달되고, 클로드가 고치거나 사용자에게 알린다. 막지는 않는다. 알려 주기만 한다.

Python 3.8 이상과 git 저장소가 있어야 한다.

## 언제 쓰나

로그인, 결제, 파일 올리기, 바깥에서 들어오는 입력을 다루는 코드를 클로드에게 맡길 때. 보안을 따로 봐 줄 사람이 없는 혼자 하는 프로젝트에서 특히 맞는다.

## 왜 이렇게 판단했나

**추천.** 다만 효과를 독립적으로 잰 자료는 없다는 점을 알고 써야 한다.

- 공식 문서가 따로 있고, 조사한 Anthropic 플러그인 다섯 개 중 가장 활발히 고쳐진다(마지막 변경 2026년 12월 5일, 2.0.23판).
- 보안 일을 하는 개발자가 써 보고 쓴 글이 있다. "싸고 빠른 첫 관문으로 쓸 만하다. 다만 정식 보안 검사를 대신하지는 못한다"는 평이다.
- 깔아서 잃을 것이 적다. 막지 않고 알려 주기만 하므로 작업이 멈추지 않는다. 드는 것은 사용량이다.

"보안 지적이 30~40% 줄었다"는 숫자가 기사에 나오지만, Anthropic이 직접 낸 숫자이고 다른 곳에서 확인한 것이 아니다. 얼마나 잘 잡는지, 헛경고가 얼마나 나는지를 독립적으로 잰 자료는 찾지 못했다.

## 조심할 점

- **사용량이 더 든다.** 2단계와 3단계는 AI를 추가로 부르고, 기본값이 가장 비싼 모델(Opus)이다. 답을 마칠 때마다 도니 작업이 길면 꽤 쌓인다.
- **사람이 직접 한 커밋은 보지 않는다.** 클로드가 한 커밋만 본다.
- **놓치거나 헛짚을 수 있다.** 경고가 없다고 안전한 것은 아니다.
- **조용히 실패하는 경우가 있다.** Python이 없거나 git 저장소가 아니면 아무 말 없이 안 돌 수 있다(써 본 사람의 글).
- 세션을 시작할 때 준비 작업을 해서 처음에 시간이 조금 걸릴 수 있다.
- **2.0.22판에서 훅이 git 명령에 넘기는 값을 확인하게 고쳤다.** 전에는 git 기록과 세션 상태 파일에서 읽은 값을 확인 없이 git 명령에 넘겼다. 지금은 커밋 번호(40자리나 64자리) 꼴인 값만 넘긴다. 지난 조사 때 본 판(12월 4일) 뒤로 이 플러그인 폴더에서 바뀐 것은 이것과 판 번호(2.0.23)뿐이다. 공식 목록의 플러그인은 기본으로 저절로 올라가고, 손으로 올리려면 `claude plugin update security-guidance@claude-plugins-official`을 친다.

## 비슷한 것

- 기본 명령 `/security-review`: 같은 목적이지만 부를 때만 돈다. 공식 문서는 둘을 같이 쓰는 것으로 설명한다. 사용량이 걱정되면 플러그인 없이 이 명령만 필요할 때 쓰는 방법도 있다.
- [권한 설정 틀](permission-template.md): 비밀 파일을 클로드의 읽기 도구로 못 읽게 막는다. 이쪽은 코드의 문제를 찾는 것이라 역할이 다르다.
