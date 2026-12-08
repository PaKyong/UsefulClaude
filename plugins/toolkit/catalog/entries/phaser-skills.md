---
id: phaser-skills
name: Phaser 4 공식 스킬 (브라우저 게임 엔진)
kind: skill
categories: [game]
signals: ["package:phaser"]
verdict: try
evidence: single
summary: 브라우저에서 도는 2D 게임 엔진 Phaser가 엔진 꾸러미 안에 함께 넣어 주는 작업 안내문(스킬). 지금 npm 판(4.2.1)에는 28개가 있다. 클로드가 옛 Phaser 3 방식으로 코드를 짜지 않게 Phaser 4의 규칙과 정확한 함수 이름을 알려 준다
start: 따로 할 것은 없다. Phaser 4 게임 일을 시키면 클로드가 복사해 둔 스킬을 저절로 읽는다. 예: "Phaser 4로 타일맵 플랫포머를 만들어 줘. 점프와 충돌은 아케이드 물리로"
install: 프로젝트에서 npm install phaser 를 한 뒤, node_modules/phaser/skills/ 안의 필요한 폴더를 프로젝트의 .claude/skills/ 로 복사한다 (모든 프로젝트에 쓰려면 ~/.claude/skills/)
grants: 부를 때만 동작한다. 복사한 스킬은 이름과 짧은 설명만 늘 실리고, 클로드가 Phaser 일을 할 때 본문을 읽는다. 훅, MCP, 바깥 연결은 없다
scope: project
sources:
  - https://data.jsdelivr.com/v1/packages/npm/phaser@4.2.1
  - https://registry.npmjs.org/phaser
  - https://github.com/phaserjs/phaser/tree/master/skills
  - https://raw.githubusercontent.com/phaserjs/phaser/master/skills/README.md
  - https://raw.githubusercontent.com/phaserjs/phaser/master/skills/phaser4-core/SKILL.md
  - https://code.claude.com/docs/en/skills.md
  - https://phaser.io/cli
checked: 2026-12-07
---

## 무엇인가

Phaser는 웹 브라우저에서 도는 2D 게임을 자바스크립트로 만드는 엔진이다. Phaser 저장소의 `skills/` 폴더에 클로드 코드 같은 코딩 AI가 읽을 작업 안내문(스킬)이 들어 있고, 엔진 꾸러미를 npm으로 받으면 같이 따라온다. 따로 깔 프로그램이 없다.

지금 `npm install phaser`로 받는 판(4.2.1, 2026년 7월)의 `skills/` 폴더에는 스킬 28개가 있다. 주제마다 하나씩이다.

- 시작: Phaser 3에서 옮기기(`v3-to-v4-migration`), 4판의 새 기능
- 기본: 게임 설정, 화면 크기 맞추기, 장면, 에셋 불러오기
- 그리기: 스프라이트, 글자, 도형, 파티클, 필터 등
- 움직임: 애니메이션, 트윈(부드럽게 움직이기), 타이머, 카메라
- 입력과 물리: 키보드·마우스·터치, 두 가지 물리 엔진, 타일맵, 소리

**개발 중인 저장소(master)는 이보다 앞서 있다.** 아직 npm에 나오지 않은 4.3.0 기준으로 스킬이 33개다. 늘어난 5개는 모든 Phaser 4 코드에 맞는 규칙(`phaser4-core`), 조명, 마스크, 직접 그리기, 3D 장면이다. `phaser4-core`에는 "Phaser 3에서 쓰던 이런 함수는 4판에 없다"는 목록이 들어 있어서, AI가 예전 자료로 배운 옛 방식을 쓰는 것을 바로잡는다. 스킬 폴더의 설명서(README)와 "모든 스킬을 4.3.0 기준으로 확인했다"는 문구도 master에만 있다. 4.3.0이 npm에 나오면 이것들이 함께 따라올 것으로 보이지만, 언제 나올지는 확인하지 못함.

## 언제 쓰나

Phaser 4로 브라우저 게임을 만들 때. 예: "Phaser 4로 타일맵 플랫포머를 만들어 줘. 점프와 충돌은 아케이드 물리로."

복사는 이렇게 한다.

```bash
npm install phaser
mkdir -p .claude/skills
cp -r node_modules/phaser/skills/physics-arcade node_modules/phaser/skills/tilemaps .claude/skills/
```

다 복사하기보다 쓸 주제 몇 개만 복사하는 편이 낫다(4.3.0이 나온 뒤에는 `phaser4-core`도 같이). 스킬마다 이름과 설명이 늘 실리기 때문이다(클로드 공식 스킬 문서 참고).

## 왜 이렇게 판단했나

**써 볼 만함.** Phaser 4를 쓴다면 시험해 볼 만하다. 엔진을 만드는 쪽의 저장소에 들어 있고 엔진 판과 같이 맞춰지며, 깔면 생기는 것은 글 파일뿐이다. 그러나 근거가 그 저장소뿐이고, 누가 관리하는지도 따로 적혀 있지 않아 엔진 쪽이 관리한다고 미루어 보았다.

- 써 본 사람의 글을 찾지 못했다. 검색에는 스킬을 모아 보여 주는 목록 사이트만 나왔다. 그 사이트들은 스킬 수를 8개, 28개로 적었는데, 28개는 지금 npm 판과 맞다. 33개는 아직 나오지 않은 master 기준이다.
- Phaser 소식 페이지 첫 화면에서는 이 스킬을 알리는 글을 찾지 못했다. README에 누가 관리하는지 따로 적혀 있지는 않다. 엔진 저장소 안에 있고 엔진의 원본 코드와 시험을 가리키므로 엔진 쪽이 관리하는 것으로 보았다.
- 깔면 생기는 것은 글 파일뿐이라 위험은 작다. Phaser를 쓴다면 시험해 볼 만하다.

## 조심할 점

- **Phaser 4 전용이다.** Phaser 3 프로젝트에 넣으면 "이 함수는 없다"는 4판 규칙과 부딪힌다. 3판에서 옮기는 중이라면 `v3-to-v4-migration` 스킬을 쓴다.
- 꾸러미를 새 판으로 올려도 이미 복사한 스킬은 그대로다. 판을 올리면 다시 복사한다.
- **다른 것과 헷갈리지 않는다.** phaser.io의 "Build with your agent"(Phaser AE)는 별개의 서비스다. 설정 명령이 npm에서 다른 꾸러미를 받아 실행하고, phaser.io 계정 로그인이 필요하고, 첫 게임 설계 뒤로는 유료 크레딧을 쓴다. 이 설명 파일의 스킬과는 다르다.
- 같은 이름을 단 남의 Phaser 스킬과 플러그인도 목록 사이트에 많다. 출처가 `phaserjs/phaser` 저장소인지 확인한다.

## 비슷한 것

- [게임 화면을 클로드가 직접 보고 확인하게 하기](game-playtest-loop.md): 브라우저 게임은 클로드가 페이지를 열어 화면을 찍어 볼 수 있다.
- [브라우저로 직접 확인하게 하기](browser-check.md), [Playwright MCP](playwright-mcp.md): 브라우저 게임을 띄워 보는 데 그대로 쓴다.
- [context7](context7.md): 최신 문서를 찾아 주는 도구. 이 스킬은 Phaser 하나에 맞춰 엔진 쪽이 직접 쓴 것이라 더 구체적이다.
- [내 스킬 만들기](custom-skills.md): 스킬이 어떻게 실리는지.
