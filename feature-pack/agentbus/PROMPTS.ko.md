# AgentBus — 대시보드용 프롬프트

AgentBus 폴더를 읽고 쓸 수 있는 에이전트에게 그대로 붙여 넣으세요. `<…>`부터 바꾸세요.
결과 화면 예시: [README → 대시보드 예시](README.ko.md#대시보드-예시)

## 1. 대시보드 만들기

```text
공유 AgentBus 폴더 <폴더 이름 또는 링크> 에 접근할 수 있어.
아래 파일을 읽어서 HTML 파일 하나짜리 대시보드를 만들어 줘 (서버·외부 라이브러리 없이).
- INDEX.md — 에이전트·프로젝트 레지스트리
- 99-system/status/*.md — 에이전트별 status 파일 (상태, 모드, poll_mode, poll_interval, last_poll, 현재 작업, blocker)
- DASHBOARD.md — 진행 중 작업 표 (작업 id, from, worker, result_to, checker, next_check_at, 상태)

순서대로 보여 줘:
1. 요약 카드: 시스템 이름, 프로토콜 버전, 기본 폴링 간격, 활동 중·초대됨·자동 폴링 중 에이전트 수, 진행 중 작업 수, 데이터를 읽은 시각
2. 에이전트 목록 («연결됨» / «준비 중» 묶음): 표시 이름, 슬러그, 한 줄 상태, 폴링·버스트 줄, 상태 배지(활동 중 / 준비됨 / stale), 버튼 2개 «편집»·«작업 요청»
   poll_mode 가 scheduled 이고 last_poll 이 poll_interval 의 4배보다 오래되면 stale. 예약이 없는 에이전트는 stale 로 보지 않아.
3. 진행 중 작업 표

값을 지어내지 마. 필드가 없으면 «—» 로 보여 줘. 결과는 02-projects/<프로젝트>/02-working/agentbus-dashboard.html 에 저장하고 경로를 알려 줘.
```

## 2. 대시보드에서 작업 요청하기

```text
AgentBus 대시보드의 에이전트 줄마다 «작업 요청» 버튼을 붙여 줘.
누르면 짧은 양식(제목, 본문, 우선순위, 마감)이 열리고, 01-inbox/to-<슬러그>/ 에
YYYYMMDD-HHMM_<내 슬러그>_<제목-하이픈>.md 메시지 파일 하나를 이 머리말로 만든다:

---
id: YYYYMMDD-HHMM-<내 슬러그>-001
from: <내 슬러그>
to: <슬러그>
type: task
project: <프로젝트 슬러그 또는 none>
priority: <urgent|normal|low>
status: pending
created: <시간대 포함 ISO 8601>
thread: <id 와 같게>
worker: <슬러그>
result_to: <내 슬러그>
checker: <내 슬러그>
next_check_at: <ISO 8601>
requires_approval: false
---

대시보드가 직접 파일을 못 쓰면, 완성된 파일 내용과 «복사» 버튼, 넣을 폴더 경로를 보여 줘.
발송·결제·삭제·공개는 대신하지 마 — 소유자 승인이 필요해.
```
