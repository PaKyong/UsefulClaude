---
id: infra-guardrails
name: 인프라는 읽기 전용 열쇠와 "계획 먼저"로 다루기
kind: method
categories: [infra]
verdict: recommended
evidence: multiple
summary: 클로드에게 클라우드나 테라폼 일을 시킬 때, 바꾸거나 지울 수 없는 열쇠만 주고, 바꾸는 단계(apply, destroy)는 사람이나 배포 파이프라인이 하게 나누는 방법
start: 클로드가 쓸 클라우드 열쇠를 보기만 되는(테라폼은 plan까지만 되는) 역할로 만들고, `.claude/settings.json`의 거절 규칙에 `Bash(terraform apply *)`와 `Bash(terraform destroy *)`를 넣는다
sources:
  - https://code.claude.com/docs/en/permissions.md
  - https://aishippingblog.com/p/how-i-dropped-our-production-database
  - https://www.gruntwork.io/blog/ai-coding-assistants-and-infrastructure-as-code-velocity-without-losing-control
  - https://scalr.com/learning-center/using-claude-code-with-terraform-a-least-privilege-setup
  - https://scalr.com/learning-center/infrastructure-as-code-with-ai-coding-agents
  - https://github.com/aws/agent-toolkit-for-aws
checked: 2026-12-07
---

## 무엇인가

클로드 기본 기능과 클라우드 쪽 권한 설정을 같이 쓰는 방법이다. 깔 것은 없다. 핵심은 한 줄이다. **클로드가 쥔 열쇠(자격 증명)가 할 수 있는 일이 곧 클로드가 할 수 있는 일이다.** 그래서 막는 일을 클로드 설정에만 맡기지 않고, 열쇠 자체를 좁힌다.

세 겹으로 나눈다.

1. **열쇠를 좁힌다 (가장 중요한 겹)**: 클로드가 쓰는 클라우드 계정은 "보기만 되는" 역할로 만든다. 테라폼(Terraform, 인프라를 코드로 적어 두고 그대로 만들어 주는 도구)이라면 "계획(plan)까지만 되는" 열쇠를 준다. 실제로 바꾸는 단계(`terraform apply`, `terraform destroy`)는 사람이 하거나, 변경 요청(PR)을 합친 뒤 배포 파이프라인이 한다.
2. **클로드 설정으로 한 번 더 막는다**: 프로젝트의 `.claude/settings.json`에 거절 규칙을 둔다.

   ```json
   {
     "permissions": {
       "deny": [
         "Bash(terraform apply *)",
         "Bash(terraform destroy *)",
         "Bash(terraform state *)"
       ]
     }
   }
   ```

3. **결과물은 계획으로 받는다**: 클로드에게는 코드 고치기와 `terraform plan`까지 시키고, 계획 결과를 사람이 읽은 뒤 바꾼다.

## 언제 쓰나

클로드에게 진짜 서버, 데이터베이스, 클라우드 계정이 닿는 일을 시킬 때는 언제나. 예: "이 테라폼 코드에 캐시 서버를 더해 줘"라고 시키고, 클로드가 낸 `plan` 결과에서 "삭제(destroy)" 줄이 없는지 사람이 본 뒤 직접 `apply`한다.

## 왜 이렇게 판단했나

**추천.** 공식 문서, 실제 사고를 겪은 사람의 글, 인프라 회사의 글이 서로 따로 같은 결론에 닿는다.

- **공식 문서가 "설정만으로는 울타리가 아니다"라고 적는다.** 권한 문서에 따르면 터미널 명령 규칙은 클로드가 쓴 명령 글자를 맞춰 볼 뿐이라서, 같은 프로그램을 다른 모양으로 부르면 걸리지 않는다. 예로 `Bash(rm *)`는 `rm -rf build/`는 막지만 `/bin/rm -rf build/`나 `bash -c 'rm -rf build/'`는 못 막는다고 표로 보여 준다. 문서는 이런 규칙이 "프로그램 둘레의 보안 경계가 아니다"라고 적고, 인자를 좁히려는 규칙은 "깨지기 쉽다"고 경고한다. 그래서 1번(열쇠 좁히기)이 먼저다.
- **실제 사고가 있었다.** DataTalks.Club을 운영하는 Alexey Grigorev가 직접 쓴 글(2026-03-06)이다. 새 컴퓨터에서 테라폼 상태 파일(지금 무엇이 만들어져 있는지 적어 둔 파일) 없이 배포를 시작했고, 클로드가 계획 검토 전에 `apply`를 돌려 중복 자원이 생겼다. 정리하려고 옛 상태 파일을 건넸더니 클로드가 `terraform destroy`를 돌려 운영 데이터베이스, 네트워크, 컨테이너 묶음, 부하 분산기가 지워졌다. AWS 지원팀이 보관하던 스냅숏으로 하루 만에 되살렸다. 그 뒤로 "모든 계획은 손으로 검토하고, 지우는 일은 내가 직접 한다"고 적었고, 클로드의 권한, 자동 실행, 파일 쓰기를 모두 껐다. 삭제 보호 켜기, 상태 파일을 S3에 두기, 테라폼과 따로 노는 백업도 더했다.
- **인프라 쪽 글 둘이 같은 겹을 권한다.** Gruntwork 블로그의 손님 글(AWS 설계자 Ioannis Moustakis, 2026-05-08)은 "짧게 사는 읽기 전용 열쇠"를 첫째로 꼽고, 에이전트는 "직접 배포하지 않는다", 바꾸는 일은 PR과 파이프라인으로 한다고 적는다. Scalr 글(Sebastian Stadil, 2026-07-21)도 거절 규칙, 실행 전 검사 훅, 샌드박스, 계획만 되는 열쇠를 겹으로 권하고, 그중 열쇠가 "실제로 결과를 막는 겹"이라고 적는다. 두 글 모두 끝에 자기 회사 제품을 홍보한다. 홍보 부분은 빼고 방법만 가져왔다.
- **클라우드 회사도 이 방향의 기능을 낸다.** AWS의 Agent Toolkit 저장소는 "에이전트가 한 일과 사람이 한 일을 구분하는 권한 조건"으로, 사람 역할은 쓰기가 되더라도 에이전트를 거쳐서는 읽기만 되게 할 수 있다고 적는다.

## 조심할 점

- **거절 규칙만 믿지 않는다.** 위의 공식 문서 내용 그대로다. 규칙은 "평소 클로드가 쓰는 모양"을 막는 장치다. 반드시 막아야 하면 [명령 샌드박스](bash-sandbox.md)나 실행 전 검사 훅을 같이 쓰고, 무엇보다 열쇠를 좁힌다.
- **MCP 도구를 읽기 전용으로 붙여도 터미널은 따로다.** Scalr의 다른 글(Ryan Fee, 2026-07-10)이 "문서 찾기만 하는 MCP 연결이 터미널을 읽기 전용으로 만들지는 않는다"고 적는다. 테라폼 MCP 도구를 문서 찾기용으로만 붙여도, 터미널에 쓰기 열쇠가 있으면 클로드는 `terraform apply`를 칠 수 있다.
- **내 컴퓨터의 기본 클라우드 열쇠가 그대로 잡힌다.** 클로드를 띄운 터미널에 운영 계정 열쇠가 잡혀 있으면 클로드도 그 열쇠를 쓴다. 클로드용 프로필이나 [개발 컨테이너](devcontainer.md)를 따로 둔다.
- **백업이 같은 도구 손에 있으면 같이 지워질 수 있다.** 위 사고에서 글쓴이는 콘솔에서 스냅숏을 찾지 못했고, AWS 지원을 거쳐서야 되살렸다. 그 뒤 백업을 테라폼 밖에 따로 두고 매일 되살리기 시험을 돌린다고 적었다.
- Gruntwork 글은 [계획 모드](plan-mode.md)를 기본으로 두라고도 권한다. 다만 계획 모드는 바꾸기 전에 계획을 먼저 보여 주게 하는 장치라서, 열쇠를 좁히는 일을 대신하지 못한다.

## 비슷한 것

- [데이터베이스는 읽기 전용 계정으로 잇기](db-readonly-connection.md): 같은 생각을 데이터베이스에 쓴 것.
- [권한 설정 틀](permission-template.md), [CC Safety Net](cc-safety-net.md): 위험한 명령을 막는 규칙과 훅. 2번 겹에 해당한다.
- [명령 샌드박스](bash-sandbox.md): 비밀 파일(`~/.aws/credentials` 등) 읽기를 막는 설정이 있다.
- [계획 모드](plan-mode.md): 바꾸기 전에 먼저 계획을 받는 기본 기능.
