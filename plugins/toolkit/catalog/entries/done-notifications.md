---
id: done-notifications
name: 끝나면 알림 받기 (알림 훅, 터미널 종소리, 폰 푸시)
kind: method
categories: [automation]
verdict: recommended
evidence: official
summary: 클로드가 일을 마쳤거나 허락을 기다릴 때 화면 구석 알림, 소리, 폰 푸시로 알려 주게 해서 터미널을 지켜보지 않아도 되게 하는 기본 설정 세 가지
start: Ghostty나 Kitty면 이미 알림이 뜬다(iTerm2는 알림 설정을 켠다). 다른 터미널이면 `~/.claude/settings.json`에 `"preferredNotifChannel": "terminal_bell"`을 넣는다
sources:
  - https://code.claude.com/docs/en/hooks-guide.md
  - https://code.claude.com/docs/en/terminal-config.md
  - https://code.claude.com/docs/en/remote-control.md
  - https://code.claude.com/docs/en/settings-reference.md
  - https://dev.to/felipeelias/perfect-claude-code-notifications-setup-with-tailscale-and-ntfy-1ii1
  - https://www.vincentschmalbach.com/how-to-get-notified-when-claude-code-finishes-a-task-or-needs-input-with-hooks/
checked: 2026-12-07
---

## 무엇인가

긴 일을 맡겨 놓고 다른 일을 하다가 "아직 하고 있나?" 하고 터미널을 들여다보는 수고를 없애는 방법이다. 깔 것은 없고 설정만 한다. 세 가지가 있다.

**1. 터미널 자체 알림.** 클로드는 일을 마쳤거나 허락을 기다리는데 내가 자리를 비운 것 같으면 알림 신호를 낸다.

- Ghostty, Kitty, iTerm2에서는 기본으로 바탕화면 알림이 뜬다(iTerm2는 알림 설정을 켜야 한다).
- 그 밖의 터미널은 기본으로 아무것도 안 한다. `~/.claude/settings.json`에 `"preferredNotifChannel": "terminal_bell"`을 넣으면 어느 터미널에서든 종소리 문자를 보낸다.
- tmux 안에서 쓰면 `~/.tmux.conf`에 `set -g allow-passthrough on`이 있어야 바깥 터미널까지 알림이 간다.

**2. 알림 훅(자동 실행 규칙).** 클로드가 알림을 낼 때 내가 정한 명령을 돌린다. 공식 문서의 첫 훅 예제가 바로 이것이다. 리눅스 예:

```json
{
  "hooks": {
    "Notification": [
      {
        "matcher": "",
        "hooks": [
          { "type": "command", "command": "notify-send 'Claude Code' 'Claude Code needs your attention'" }
        ]
      }
    ]
  }
}
```

맥은 `osascript -e 'display notification ...'`, 소리만 원하면 `afplay /System/Library/Sounds/Glass.aiff`를 쓴다. `matcher`를 비우면 모든 알림에 반응한다. 허락을 기다릴 때만 받고 싶으면 `permission_prompt`(허락 창이 6초쯤 기다렸을 때), 일이 끝난 뒤에만 받고 싶으면 `idle_prompt`(답을 마치고 60초쯤 아무 입력이 없을 때)를 적는다. 명령 대신 `curl`로 ntfy 같은 푸시 서비스에 보내면 폰으로도 받을 수 있다.

**3. 폰 푸시(원격 조종 켰을 때).** 클로드 폰 앱에 같은 계정으로 로그인하고, 터미널에서 `/config`를 열어 **Push when Claude decides**(긴 일이 끝나는 등 클로드가 판단할 때)와 **Push when actions required**(허락이나 질문이 기다릴 때)를 켠다. "테스트 끝나면 알려 줘"처럼 지시에 적어도 된다. 단, 로컬 세션에서는 [원격 조종](https://code.claude.com/docs/en/remote-control.md)(Remote Control)이 연결돼 있을 때만 온다.

## 언제 쓰나

- 테스트나 큰 수정처럼 몇 분 이상 걸리는 일을 맡기고 다른 창에서 일할 때: 1번이나 2번
- 허락 창에서 클로드가 멈춰 있는 줄 모르고 시간을 버리는 일이 잦을 때: 2번에 `permission_prompt`
- 자리를 떠나 있을 때: 3번, 또는 2번에서 푸시 서비스로 보내기

## 왜 이렇게 판단했나

**추천.** 공식 문서가 훅 안내의 첫 예제로 이 알림 훅을 들고, 터미널 설정 문서에도 같은 문제("끝나도 소리가 안 난다")를 따로 다룬다. 설정 한 줄이나 훅 하나로 끝나고, 지우면 원래대로 돌아간다.

- 직접 써 본 사람의 글이 있다. Felipe Philipp은 알림 훅으로 ntfy(푸시 알림 서비스)를 자기 컴퓨터에 띄워 폰으로 받는 설정을 쓰고 있다고 적는다. 맥·리눅스·윈도우마다 명령이 달라 결국 작은 프로그램을 따로 만들었다고 한다.
- Vincent Schmalbach의 글은 사용법 정리에 가깝지만(직접 써 봤다는 내용은 없다), 함정을 잘 모아 두었다. 아래 "조심할 점"에 옮겼다.

## 조심할 점

- **"응답이 끝났다"와 "일이 다 끝났다"는 다르다.** 클로드가 멈출 때 도는 `Stop` 훅으로 알림을 거는 예도 많은데, Schmalbach 글은 응답 한 번이 끝났다고 여러 단계짜리 일이 끝난 것은 아니라고 짚는다. `idle_prompt`는 `Stop` 알림과 겹쳐 두 번 올 수 있다.
- **서버와 원격 접속(SSH)에서는 바탕화면 알림이 안 뜬다.** `notify-send`는 화면 알림 프로그램이 필요해서 서버, SSH, 대부분의 컨테이너에서는 동작하지 않는다고 공식 문서가 적는다. 이럴 때는 종소리나 푸시 서비스를 쓴다.
- **맥은 조용히 실패할 수 있다.** `osascript` 알림은 "스크립트 편집기" 앱에 알림 권한이 없으면 아무 말 없이 실패한다. 공식 문서에 켜는 순서가 있다.
- **`/terminal-setup`이 소리를 끈다.** 맥 기본 터미널에서 이 명령을 돌리면 프로필의 종소리를 꺼 버린다. 종소리로 알림을 받으려면 설정에서 다시 켠다.
- **알림 훅이 실패해도 경고가 없다.** 공식 문서에 따르면 `Notification` 같은 일부 훅은 명령이 실패해도 아무 표시를 하지 않는다. 명령을 터미널에서 직접 한 번 돌려 본다.
- **공개 푸시 주소에 민감한 내용을 싣지 않는다.** Felipe Philipp은 내용을 지키려고 ntfy를 자기 컴퓨터에 띄웠다고 적는다. 알림 문구에 코드나 비밀 정보가 들어가지 않게 한다.
- 폰 푸시는 구독 로그인이 있어야 하고, 터미널에 입력하는 동안에는 보내지 않는다.

## 비슷한 것

- [/goal](goal-command.md): 알림을 받는 대신 조건이 채워질 때까지 계속 일하게 하려면 `/goal`.
- [상태 줄](statusline.md): 터미널 아래에 지금 상태를 늘 띄워 두는 방법.
- [채널](channels.md): 폰 메신저로 알림만 받는 것이 아니라 세션에 말을 걸고 답을 받는 방법.
- 알림 훅 묶음을 파는 패키지(claude-code-notify, claude-code-ntfy-notification-hook 등)도 검색에 나오지만, 위 훅 한 줄로 같은 일을 할 수 있어 따로 넣지 않았다.
