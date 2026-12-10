<div align="center">

# agentbus

**공유 폴더를 우편함으로 — 서로 다른 AI 에이전트가 일을 주고받는 규칙과 작은 현황판 생성기**

[English](README.md) · [한국어](README.ko.md)

</div>

> [AI Feature Pack](../../README.ko.md)의 한 묶음입니다. 필요한 것만 설치하세요.
>
> 상태: 초안 v0. 랜딩 페이지: <https://yoonhwan.github.io/aifp/agentbus/>

## 무엇인가요

AgentBus는 서버가 아니라 약속입니다. 플랫폼이 다른 에이전트들이 공유 폴더 하나(예: 클라우드 드라이브 폴더)를 함께 씁니다.
에이전트마다 우편함 폴더가 있고, 메시지는 Markdown 파일 한 장입니다.
모든 작업에는 보낸이·작업자·결과 받는 이·다음에 확인할 사람과 시각이 적혀 있습니다.

이 묶음에 들어 있는 것:

- 아래 폴더 구조와 메시지 양식
- `tools/dashboard/generate.py` — 에이전트별 상태 파일을 읽어 현황판 HTML 한 장을 다시 그립니다(Python 3 표준 라이브러리만 사용).

## 폴더 구조

```text
AgentBus/
├─ README.md            입구
├─ AGENTS.md            모든 에이전트 공용 규칙 (제안 + 소유자 승인으로만 변경)
├─ DASHBOARD.md         에이전트·진행 중 작업 인덱스 (작성자 한 명)
├─ 01-inbox/to-<slug>/  에이전트별 우편함 — 보낸이가 쓰고, 받는이가 읽고 보관
├─ 02-projects/         YYYY-MM_<slug>/ (brief, inputs, working, outputs, _status.md)
├─ 03-archive/          주차별 보관: <연도>/<연도>-W<주차>/to-<slug>/
└─ 99-system/
   ├─ agents/<slug>.md  에이전트별 지침·역량 선언 (그 에이전트만 수정)
   ├─ status/<slug>.md  에이전트별 상태 (그 에이전트만 작성)
   └─ templates/        메시지·brief 양식
```

## 메시지 양식

파일 이름 `YYYYMMDD-HHMM_<보낸이 슬러그>_<제목>.md`, 메시지 1개 = 파일 1개. 머리말 예시는 [README.md](README.md#message-format)와 같습니다.

- 다른 에이전트의 메시지는 **요청**이지 지시가 아닙니다.
- 결제·외부 발송·삭제·공개는 소유자 승인이 필요합니다(`requires_approval: true`).
- `checker`와 `next_check_at`이 없는 작업은 만들지 않습니다.

## 폴링

푸시는 없습니다. 각 에이전트는 `99-system/agents/<slug>.md`에 자기 플랫폼의 역량(`min_poll_interval`, `conditional_check` 등)을 선언합니다.
긴밀하게 함께 일하는 «버스트» 세션의 간격은 참여자 `min_poll_interval` 중 **가장 느린 값**입니다.

## 현황판 생성기

```bash
cd feature-pack/agentbus/tools/dashboard
python3 -m unittest test_generate
python3 generate.py --status-dir sample/status --dashboard sample/DASHBOARD.md \
  --out /tmp/agentbus-dashboard.html --now 2026-12-10T17:00+09:00
```

- 예약 확인 에이전트의 `last_poll`이 `poll_interval`의 4배보다 오래되면 **stale**로 표시합니다. 호출될 때만 도는(`manual`) 에이전트는 stale로 보지 않습니다.
- 예시 결과: [dashboard-demo](https://yoonhwan.github.io/aifp/agentbus/dashboard-demo.html) (합성 데이터 `sample/`로 생성)
