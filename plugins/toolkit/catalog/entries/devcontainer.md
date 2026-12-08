---
id: devcontainer
name: 개발 컨테이너 안에서 클로드 돌리기 (dev container)
kind: method
categories: [infra]
verdict: recommended
evidence: official
summary: 프로젝트에 도커 컨테이너 설정 파일을 두고 클로드를 그 안에서 돌려, 클로드가 실행하는 명령이 내 컴퓨터가 아니라 컨테이너 안에서 돌게 하는 공식 방법
start: 저장소에 클로드 기능을 넣은 `.devcontainer/devcontainer.json`을 두고, VS Code에서 "Dev Containers: Rebuild Container"를 실행한 뒤 컨테이너 터미널에서 `claude`를 쳐서 로그인한다
sources:
  - https://code.claude.com/docs/en/devcontainer.md
  - https://github.com/anthropics/claude-code/issues/19978
  - https://freecodecamp.org/news/claude-code-in-a-docker-sandbox
  - https://docs.docker.com/ai/sandboxes/agents/claude-code.md
checked: 2026-12-07
---

## 무엇인가

개발 컨테이너(dev container)는 "이 프로젝트는 이런 도커 환경에서 작업한다"를 설정 파일로 적어 두는 표준이다. VS Code, GitHub Codespaces, JetBrains 편집기, Cursor가 이 파일을 읽어 컨테이너를 띄우고, 편집기의 터미널과 빌드 도구를 그 안에서 돌린다. 클로드를 이 컨테이너 안에 깔면 클로드가 실행하는 명령도 컨테이너 안에서 돈다. 고친 파일은 내 컴퓨터의 저장소에 그대로 보인다.

공식 문서가 알려 주는 가장 작은 설정은 이렇다. 저장소에 `.devcontainer/devcontainer.json`으로 둔다.

```json
{
  "image": "mcr.microsoft.com/devcontainers/base:ubuntu",
  "features": {
    "ghcr.io/anthropics/devcontainer-features/claude-code:1.0": {}
  }
}
```

그다음 VS Code에서 "Dev Containers: Rebuild Container"를 실행하고, 컨테이너 터미널에서 `claude`를 쳐서 로그인한다.

공식 문서가 더 다루는 것:

- **다시 만들어도 로그인 유지**: 컨테이너를 다시 만들면 홈 폴더가 지워진다. 이름 붙인 저장 공간(볼륨)을 `~/.claude`에 붙이고 `CLAUDE_CONFIG_DIR`를 같은 경로로 두면 로그인과 설정이 남는다.
- **팀 규칙 강제**: 도커 파일에서 `/etc/claude-code/managed-settings.json`을 넣으면 가장 높은 순위의 설정이 된다. 다만 저장소 쓰기 권한이 있는 사람은 이 줄을 지울 수 있다.
- **바깥 접속 제한**: Anthropic이 낸 본보기 컨테이너에는 허락한 곳으로만 나가게 하는 방화벽 스크립트(`init-firewall.sh`)가 들어 있다. 본보기는 "관리되는 기본 이미지가 아니라 동작하는 예시"라고 문서가 적는다.
- **확인 창 없이 돌리기**: 컨테이너는 일반 사용자로 돌고 명령이 컨테이너 안에 갇히므로 `--dangerously-skip-permissions`(확인 창을 모두 끄는 옵션)를 쓸 수 있다고 적는다. 관리자(root)로 띄우면 이 옵션은 거절된다.

## 언제 쓰나

- 팀원 모두가 같은 도구 판으로 작업해야 할 때. 도커 파일 하나로 맞춘다.
- 클로드에게 오래, 확인 창 없이 일을 맡기고 싶은데 내 컴퓨터 전체를 맡기기는 싫을 때. 예: 컨테이너 안에서 "테스트가 다 통과할 때까지 고쳐"를 밤새 맡긴다.
- 인프라 일을 하면서 클라우드 열쇠(자격 증명)를 내 컴퓨터의 것과 떼어 두고 싶을 때. 컨테이너에는 그 일에 필요한 좁은 열쇠만 넣는다.

## 왜 이렇게 판단했나

**추천.** 클로드 공식 문서가 한 페이지를 들여 설명하는 방법이고, 따로 깔 플러그인이 없다. 도커만 있으면 된다.

- 공식 문서가 설정, 로그인 유지, 팀 규칙, 방화벽, 확인 창 끄기까지 단계별로 적는다.
- 같은 생각(클로드를 컨테이너 안에 가두고 돌리기)을 도커 회사도 "Docker Sandboxes"라는 제품으로 낸다. 도커 문서에 클로드 코드 페이지가 따로 있다.
- 직접 써 본 글이 하나 있다. Chirag Agrawal(freeCodeCamp, 2026-10-06)은 맥에서 Docker Sandboxes(`sbx` 0.43.0)로 작은 Flask 프로젝트를 맡겼다. 끝점 추가, 테스트 작성, 이미지 빌드, 테스트 실행까지 확인 창 없이 끝냈다고 적었다. 글쓴이는 "결과는 v0.43.0 기준"이라고만 적었다. 개발 컨테이너가 아니라 도커의 다른 제품이고, 맥 한 대에서 작은 작업 하나로 해 본 것이라 무게를 낮춰 본다.

## 조심할 점

- **컨테이너가 열쇠 도둑까지 막지는 않는다.** 공식 문서의 경고: 확인 창을 끄고 돌리면 나쁜 프로젝트가 컨테이너 안에 있는 것은 무엇이든 빼낼 수 있고, `~/.claude`에 있는 클로드 로그인 정보도 포함된다. 믿는 저장소에서만 쓰라고 한다.
- **내 컴퓨터의 비밀 파일을 컨테이너에 붙이지 않는다.** 문서는 `~/.ssh`나 클라우드 자격 증명 파일을 붙이지 말고, 저장소 하나에만 듣거나 금방 만료되는 열쇠를 쓰라고 한다. 클라우드 열쇠는 파일을 붙이지 말고 환경 변수(`containerEnv`)나 Codespaces 비밀값으로 넣으라고 한다.
- **작업 폴더는 내 컴퓨터와 이어져 있다.** 확인 창을 끄면 클로드는 붙여 둔 작업 폴더의 파일을 무엇이든 고칠 수 있고, 그 변경은 바로 내 컴퓨터에 나타난다. freeCodeCamp 글쓴이는 보통의 `git diff`에 새로 생긴 git 훅(`.git/hooks`)이 안 보였다고 적었다.
- **방화벽은 "어디로"만 막는다.** 허락한 곳으로 무엇을 보내는지는 막지 못한다(freeCodeCamp 글).
- **공식 문서끼리 말이 엇갈린 적이 있다.** GitHub 문제 제기 #19978은 모범 사례 페이지가 "인터넷이 없을 때만" 확인 창 끄기를 쓰라고 하는데 개발 컨테이너 페이지는 방화벽이 있으면 된다고 해서 서로 맞지 않는다고 짚었다. 지금의 개발 컨테이너 문서를 따랐다. 확인 창을 끄는 대신 자동 모드(검사 모델이 대신 보는 방식)를 쓰라는 대안도 같은 문서에 있다.
- 기능(feature)은 늘 최신 클로드를 깔고, 컨테이너 안에서 스스로 업데이트한다. 판을 고정하려면 도커 파일에서 판을 지정해 깔고 `DISABLE_AUTOUPDATER=1`을 둔다.
- Docker Sandboxes는 기본으로 `--dangerously-skip-permissions`를 붙여 클로드를 띄운다(도커 문서). 내 컴퓨터의 `~/.claude` 설정은 그 안에서 보이지 않는다.

## 비슷한 것

- [명령 샌드박스 (/sandbox)](bash-sandbox.md): 컨테이너 없이 운영체제 기능으로 명령에 울타리를 친다. 더 가볍다. 공식 문서의 "sandbox environments" 페이지가 둘을 비교한다.
- Docker Sandboxes(`sbx run claude`): 도커가 만든 같은 계열의 도구. 위 출처 참고.
- [인프라는 읽기 전용 열쇠와 "계획 먼저"로 다루기](infra-guardrails.md): 컨테이너 안에 어떤 열쇠를 넣을지에 대한 방법.
