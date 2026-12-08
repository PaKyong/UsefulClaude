---
id: text-diagrams
name: 글로 그림 그리기 (Mermaid로 흐름도·구조도 쓰기)
kind: method
categories: [docs]
verdict: try
evidence: multiple
summary: 흐름도나 구조도를 그림 파일 대신 Mermaid라는 짧은 글 문법으로 클로드에게 쓰게 하는 방법. 깃허브는 마크다운 안의 이 글을 그림으로 바로 보여 준다
start: 클로드에게 "데이터 처리 순서를 Mermaid 흐름도로 README에 넣어 줘"처럼 말한다. 깃허브에서 그 파일을 열면 그림으로 보인다
sources:
  - https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams
  - https://code.claude.com/docs/en/output-styles.md
  - https://github.com/mermaid-js/mermaid-cli
  - https://mcp.directory/blog/drawio-vs-excalidraw-vs-mermaid-vs-penpot-skills-2026
checked: 2026-12-07
---

## 무엇인가

보고서나 README에 흐름도를 넣고 싶을 때 쓰는 방법이다. 클로드 기본 기능만으로 되고 깔 것이 없다.

Mermaid는 그림을 글로 적는 문법이다. 클로드에게 "데이터 처리 순서를 Mermaid 흐름도로 README에 넣어 줘"라고 하면 이런 글을 쓴다.

````markdown
```mermaid
flowchart LR
  A[원본 CSV] --> B[결측 처리]
  B --> C[모델 학습]
  C --> D[보고서]
```
````

깃허브는 `mermaid`라고 표시한 코드 칸을 이슈, 변경 요청(PR), 위키, 마크다운 파일에서 그림으로 보여 준다(깃허브 문서). 그림 파일이 따로 필요하면 Mermaid 명령줄 도구(`mmdc`)로 SVG, PNG, PDF로 바꾼다. 이 도구는 마크다운 파일 안의 Mermaid 칸을 찾아 그림으로 바꿔 넣는 기능도 있다.

## 언제 쓰나

- 분석 보고서에 "데이터가 어디서 와서 어떻게 가공되는지"를 한 장으로 보여 줄 때.
- 코드가 바뀔 때마다 구조도도 고쳐야 할 때. 글이라서 클로드가 코드와 같이 고치고, git에서 바뀐 줄을 볼 수 있다.
- 늘 그림부터 보여 주길 원하면 출력 방식(아래 "비슷한 것")에 "설명할 때 Mermaid 그림부터"라고 적어 둘 수 있다. 공식 출력 방식 문서의 예가 바로 이것이다.

## 왜 이렇게 판단했나

**써 볼 만함.** 깃허브가 공식으로 그려 주고, 클로드 공식 문서도 예로 들 만큼 흔한 방법이라 따라 해서 잃을 것이 없다. 하지만 클로드 코드와 함께 써 본 결과를 적은 독립된 글은 찾지 못했다. 찾은 것은 대부분 스킬 소개 목록이었다.

- 깃허브 문서: 어디서 그림으로 보이는지 확인했다.
- 클로드 코드 공식 출력 방식 문서: "설명할 때 Mermaid 그림부터"라는 예시가 실려 있다.
- MCP.Directory 비교 글(2026년 5월): Mermaid는 넷(draw.io, Excalidraw, Mermaid, Penpot) 가운데 마크다운 안에 사는 유일한 것이라 README와 PR에 맞는다고 했다. 다만 직접 시험한 결과는 없고 공개 자료를 모은 글이다.

## 조심할 점

- **첫 시도의 문법이 생각보다 자주 틀린다**(MCP.Directory 글. 얼마나 자주인지 숫자는 없다). 그림이 깨진 채로 문서에 들어가지 않게, `mmdc`로 한 번 그려 보게 하거나 깃허브 미리 보기로 확인한다. `mmdc`는 노드 꾸러미라 따로 깔아야 한다.
- 모양을 세밀하게 고르기는 어렵다. 자리 배치는 도구가 알아서 한다. 회사 발표용으로 다듬어야 하면 [draw.io 플러그인](drawio-plugin.md)이 낫다.
- 깃허브가 아닌 곳(워드, 일부 위키)은 Mermaid 글을 그림으로 보여 주지 않는다. 그런 곳에는 그림 파일로 바꿔서 넣는다.

## 비슷한 것

- [draw.io 플러그인](drawio-plugin.md): Mermaid로 쓴 것을 손으로 고칠 수 있는 draw.io 그림으로 바꿔 준다.
- [아티팩트로 공유하기](artifacts-share.md): 아티팩트 페이지 안에 그림을 그릴 때 클로드가 따르는 기본 안내문(`/artifact-diagramming`)이 있다.
- 목록의 [출력 방식](output-styles.md): "설명할 때 그림부터"를 세션 내내 지키게 하는 기본 기능.
