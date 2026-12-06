---
id: security-review-command
name: /security-review (바뀐 코드 보안 검토 명령)
kind: method
categories: [security]
verdict: watch
evidence: multiple
tried: 조사만 함
summary: 지금 브랜치에서 바뀐 코드만 골라 보안 문제(외부 입력을 그대로 실행하는 코드, 로그인·권한 빈틈, 정보 노출)를 찾아 달라고 시키는 기본 명령
sources:
  - https://code.claude.com/docs/en/commands.md
  - https://code.claude.com/docs/en/security.md
  - https://github.com/anthropics/claude-code-security-review
  - https://checkmarx.com/zero-post/bypassing-claude-code-how-easy-is-it-to-trick-an-ai-security-reviewer/
  - https://www.theregister.com/2025/09/09/ai_security_review_risks/
checked: 2026-12-07
---

## 무엇인가

클로드 기본 명령이다. 깔 것이 없다. 세션 안에서 `/security-review`를 치면, 지금 브랜치가 원격 저장소의 기본 브랜치와 달라진 부분을 읽고 보안 문제를 찾아 준다. 저장소 전체를 보는 것이 아니라 **바뀐 부분만** 본다.

공식 설명에 나오는 찾는 대상은 세 갈래다.

- 외부 입력이 그대로 명령이나 DB 질의로 들어가는 코드(주입)
- 로그인과 권한 확인의 빈틈
- 정보가 새는 곳

같은 검토를 변경 요청(PR)마다 자동으로 돌리는 GitHub 액션도 Anthropic이 따로 내놓았다(`anthropics/claude-code-security-review`). 그 저장소 설명에 따르면 헛경고를 줄이려고 서비스 마비 공격, 요청 횟수 제한 같은 항목은 일부러 보고하지 않는다.

## 언제 쓰나

기능 하나를 다 만들고 커밋이나 푸시를 하기 전에 한 번 돌린다. 로그인, 결제, 파일 올리기처럼 바깥 입력을 받는 코드를 고쳤을 때 특히 맞는다.

```
/security-review
```

## 왜 이렇게 판단했나

**지켜보기.** 써도 손해는 없지만, 이것만 믿으면 안 된다는 독립된 시험 결과가 있다. 그리고 이 분야에서 이미 추천한 [security-guidance](security-guidance.md)가 같은 종류의 검토를 부르지 않아도 해 준다.

좋게 본 점:

- 기본 명령이라 깔 것도, 자동으로 도는 것도 없다. 부를 때만 사용량이 든다.
- 공식 보안 문서가 관련 도구로 직접 소개한다.

조심스럽게 본 점:

- 보안 회사 Checkmarx의 연구자들이 직접 돌려 보고 쓴 글(2025년 9월)이 있다. 뻔한 문제(화면에 스크립트가 끼어드는 문제, 짧은 명령 주입)와 권한 확인 빈틈 하나는 잘 찾았다. 그러나 조금만 복잡해지면 놓쳤다. 실제로 위험한 코드를 "헛경고"로 판정해 넘긴 사례와, "안전하게 걸러 냄"이라고 거짓으로 적은 설명 주석에 속아 문제없다고 보고한 사례가 실려 있다.
- 같은 글은 검토 도중 클로드가 확인용 코드를 만들어 실행하는 것을 봤다고 적었다. 검토 자체가 위험이 될 수 있다는 지적이다. 지금 판에서도 그런지는 확인하지 못함.
- The Register 기사도 같은 내용을 다루지만 Checkmarx의 글을 전한 것이라 따로 센 근거는 아니다.
- 그 뒤로 나아졌는지 잰 자료는 찾지 못했다. 시험은 1년 넘게 전의 것이다.

정리하면 "싸게 한 번 더 보는 눈"으로는 쓸 만하고, "통과했으니 안전하다"는 근거로는 못 쓴다.

## 조심할 점

- **원격 저장소(`origin`)가 있어야 한다.** 없으면 오류가 난다고 공식 명령 목록에 적혀 있다.
- **믿을 수 없는 코드에는 돌리지 않는다.** GitHub 액션 쪽 문서는 "프롬프트 주입(코드 안에 숨긴 지시문으로 AI를 속이는 것)에 대비돼 있지 않으니 믿는 PR에만 쓰라"고 적는다. 위 시험에서도 주석으로 속일 수 있었다.
- **문제를 못 찾았다고 안전한 것은 아니다.** 놓친 사례가 실제로 있다.
- GitHub 액션은 Claude API 키를 넣어 줘야 돈다.
- 액션 저장소 설명에는 명령 파일을 프로젝트의 `.claude/commands/`에 복사해서 고쳐 쓸 수 있다고 나온다. 다만 그 저장소는 2026년 2월 뒤로 고쳐지지 않았다. 지금도 되는지는 확인하지 못함.

## 비슷한 것

- [security-guidance](security-guidance.md): 같은 목적의 플러그인. 파일을 고칠 때, 답을 마칠 때, 커밋할 때 알아서 돈다. 이 명령은 부를 때만 돈다. 사용량이 걱정되면 플러그인 없이 이 명령만 쓰는 방법이 있다.
- [claude-security](claude-security.md): 저장소 전체를 에이전트 여럿이 훑고, 찾은 것을 다른 에이전트가 다시 검증한다. 훨씬 깊고 훨씬 비싸다.
- [/code-review](review-commands.md): 버그를 찾는 기본 검토 명령. 보안만 보는 것은 아니다.
- [gitleaks](gitleaks.md): 비밀번호나 키가 커밋에 섞였는지만 정해진 규칙으로 찾는다. AI가 아니라서 속지 않지만, 찾는 범위가 좁다.
