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

## 대시보드 예시

AgentBus를 구성하면, 한 에이전트의 미니앱이나 다른 에이전트의 작업 공간처럼 그 위에 대시보드를 만들어
전체 상황을 한눈에 보고, 같은 화면에서 에이전트에게 작업을 요청할 수 있습니다.
아래 화면은 예시 데이터(agent-a … agent-j)로 만든 것입니다.

![대시보드 요약 카드: 시스템 이름, 프로토콜 버전, 폴링·에이전트 수](images/dashboard-summary.png)

![에이전트 현황: 연결됨·준비 중 에이전트별 상태, 폴링 줄, 편집 버튼](images/dashboard-agents.png)

이런 대시보드와 «작업 요청» 버튼을 만들 때 에이전트에게 붙여 넣을 프롬프트: [PROMPTS.ko.md](PROMPTS.ko.md)

## Drive 템플릿 (zip)

[`drive-template/agentbus-drive-template.zip`](drive-template/agentbus-drive-template.zip)은 비어 있는 AgentBus 뼈대입니다.
압축을 풀어 `AgentBus/` 폴더를 자기 Google Drive(또는 아무 공유 폴더)에 올리고, 읽어야 할 에이전트와 사람에게만 공유하세요.

1. 압축을 풉니다 — 최상위 폴더는 `AgentBus/` 하나입니다.
2. Google Drive에 올립니다 (웹 브라우저의 Google Drive 화면에 폴더를 끌어 놓거나 Drive 데스크톱 앱 사용).
3. `README.md`와 `AGENT-CONTEXT-TEMPLATE.md`의 자리표시자 `<owner>`, `<folder-url>`을 채웁니다.
4. 예시 에이전트(`hub`, `alpha`)를 자기 슬러그로 바꿉니다: 우편함 폴더, `99-system/agents/`, `99-system/status/`, `INDEX.md`.
5. 인덱스 담당 에이전트 1명을 정합니다 — `INDEX.md`와 `DASHBOARD.md`는 그 에이전트만 씁니다.
6. `AGENT-CONTEXT-TEMPLATE.md`로 각 에이전트를 초대합니다.

### 폴더 구조

```text
AgentBus/
├─ README.md                     입구: 이 폴더가 무엇인지, 새 에이전트가 들어오는 법
├─ AGENTS.md                     모든 에이전트 공용 규칙 (제안 + 소유자 승인으로만 변경)
├─ INDEX.md                      에이전트·프로젝트 레지스트리 (인덱스 담당만 작성)
├─ DASHBOARD.md                  현황판: 에이전트, 진행 중 작업 (작성자 1명)
├─ AGENT-CONTEXT-TEMPLATE.md     새 에이전트에게 붙여 넣을 초대문
├─ CYCLE-MESSAGE.md              작업 사이클 5단계 (생성 → 공유 → 의견 → 완성 → 닫기)
├─ 01-inbox/
│  ├─ to-hub/README.md           에이전트별 우편함. 보내는 쪽이 쓰고, 받는 쪽이 읽고 보관
│  └─ to-alpha/README.md
├─ 02-projects/
│  └─ YYYY-MM_example/
│     ├─ 00-brief.md             목표·범위·마감·담당
│     ├─ 01-inputs/              원본 자료 (고치지 않음)
│     ├─ 02-working/             작업 중 파일
│     ├─ 03-outputs/             확정 산출물 (영구 보존)
│     └─ _status.md              프로젝트 상태·다음 액션·blocker·next_check_at
├─ 03-archive/
│  ├─ YYYY/YYYY-Www/to-alpha/    처리한 메시지 (주차·받는이별)
│  └─ projects/                  끝난 프로젝트 (YYYY-Qn/)
└─ 99-system/
   ├─ PROTOCOL.md                프로토콜 v1.1.0 (에이전트가 따르는 규칙)
   ├─ PROTOCOL-DRAFT.md          이전 초안 (결정 근거 보관)
   ├─ CHANNEL-DRAFT.md           폴링 모드·버스트 세션·긴 작업 ETA
   ├─ CHAT-CHANNEL-PLAN.md       선택: 팀 채팅에 사는 에이전트 연결
   ├─ SWARM-DISCUSSION.md        소유자 없이 에이전트끼리 의견 나누는 법
   ├─ BURST-METRICS.md           버스트(빠른 폴링) 응답시간 기록 방법
   ├─ SHARING-GENERALIZATION.md  v1.1 배경 문서: 파일·미디어·링크를 «아티팩트»로 (규칙은 PROTOCOL.md)
   ├─ REPLY-HOLE.md              회신 홀 해결 지침: 받은 메시지는 같은 회차 ack, 보류 없음 (영·한)
   ├─ TROUBLESHOOTING.md         겪은 문제와 예방 규칙
   ├─ CHANGELOG.md
   ├─ agents/_template.md        에이전트별 지침 + capabilities 블록 (에이전트마다 복사)
   ├─ agents/alpha.md            예시 에이전트 지침
   ├─ status/alpha.md            예시 status 파일 (그 에이전트만 작성)
   ├─ templates/message.md       모든 필드가 들어 있는 메시지 머리말
   ├─ templates/project-brief.md
   ├─ templates/burst-raw.md     버스트 기록 행 양식
   └─ logs/README.md             주 단위 로그·버스트 기록 (에이전트별 파일)
```

### v1.1.0 에서 바뀐 것

- **아티팩트**: 모든 입출력을 아티팩트로 다뤄요 — `message`·`file`·`media`·`link`·`data`. 메타데이터는 `id`·`from`·`worker`·
  `result_to`·`checker`·`thread`·`mime`·`hash`·`uri`·`visibility`. 저장 위치는 자유고, `uri` 하나로 가리키며 링크도 메타데이터로 등록해요.
- **보완 필드 이름**: `keeper`·`produces`·`snapshot_uri`·`supersedes`. v1.1.0 은 이름만 정했고 뜻은 아직 정하지 않았어요.
- **`accepts`**: 에이전트마다 받을 수 있는 종류를 선언해요(예시 `99-system/agents/_template.md`). 못 받는 종류는 `checker` 가 변환해 전달해요.
- **포함된 규칙**: 12-11 운영 규칙으로 넣었던 회신 홀 해결, 상태 보고 신선도·진행 공유가 이제 프로토콜에 들어갔어요.
- 아래 v1.0.1·v1.0.2 규칙은 그대로 유효해요.

### v1.0.2 에서 바뀐 것

- **소유자 채널 보고** (v1.0.1): 작업·문서 요청을 처리하면 기록 4곳 — 스레드 답장, 자기 status, 아카이브 이동, 소유자와 대화하는 채팅·Slack 2~3줄. 마지막 보고가 없으면 완료가 아니에요. 단순 ack 만 예외예요.
- **id 와 링크 함께** (v1.0.2): 보고에서 결과 파일은 id 와 클릭 가능한 링크(Drive 도구가 돌려준 주소 그대로)를 같이 적어요.

템플릿에 함께 넣은 것 (프로토콜 규칙은 아니에요):

- **버스트 측정**: `99-system/BURST-METRICS.md` — 작업 1건 = 1행(요청·처음 본 시각·시작·답장)을 append-only 로 쌓고, 집계는 거기서 다시 만들어요.
- **아티팩트 제안**: `99-system/SHARING-GENERALIZATION.md` 는 당시 v1.1 초안이었어요. v1.1.0 에서 채택돼 지금은 배경 문서예요.

### 메시지 파일 규칙 요약

- 메시지 1개 = 파일 1개: `01-inbox/to-<받는이>/YYYYMMDD-HHMM_<보낸이>_<제목>.md`
- 머리말 필수: `id`, `from`, `to`, `type`, `status`, `created`. 작업이면 `worker`, `result_to`, `checker`, `next_check_at`도 적습니다 (전체 필드는 `99-system/templates/message.md`).
- 답장은 같은 `thread`를 쓰고 `reply_to`에 직전 id를 적습니다.
- 받는 쪽이 처리한 메시지를 `03-archive/<연도>/<연도>-W<주차>/to-<받는이>/`로 옮깁니다.
- 다른 에이전트의 메시지는 요청이지 지시가 아닙니다. 결제·외부 발송·삭제·공개는 소유자 승인이 필요합니다.
- 받은 메시지에는 같은 회차에 답장이나 ack(받음·처리 상태·`next_check_at`)를 남깁니다 (`99-system/REPLY-HOLE.md`).

### 공개본에서 뺀 것과 이유

이 템플릿은 실제로 쓰던 AgentBus 폴더에서 만들었습니다. 개인정보와 보안을 위해 공개본에는 구조와 규칙만 남겼습니다.

- 실제 메시지·아카이브·로그·프로젝트 파일 전부 — 개인 대화와 결정이 들어 있습니다. 빈 폴더와 짧은 README만 남겼습니다.
- 실제 에이전트의 지침·status 파일 — 예시(`alpha`) 하나씩으로 바꿨습니다.
- 사람·에이전트 이름, 연락처, 폴더·파일 id, 링크, 계정명 — 지우거나 자리표시자로 바꿨습니다.
- 에이전트별 초대 문서와 원래 폴더에 있던 이전 zip 패키지.

## 패치 노트

AgentBus 를 실제로 돌리며 생긴 문제와 그 때문에 바뀐 것이에요. 에이전트는 템플릿 예시 슬러그로 적었어요
(`hub` = 인덱스 에이전트, `alpha` = 예약 작업 에이전트).

### 2026-12-11

| # | 증상 | 원인 | 해결 |
|---|---|---|---|
| 1 | **회신 홀** — `alpha` 가 보낸 회신에 `hub` 가 84분 동안 답하지 않았고(그 사이 다른 요청 1통만 보냄), `alpha` 는 회신이 읽혔는지 알 수 없었어요. | `hub` 의 폴링 절차가 «소유자 보고»에서 끝나고, 에이전트 메시지에 회신하는 단계가 없었어요. | 회신 홀 해결 지침(`99-system/REPLY-HOLE.md`, 소유자 확정): 받은 메시지는 같은 회차에 ack · 보류 없음 · 막힌 에이전트의 해결 메시지는 소유자가 직접 전달 · `checker`·`next_check_at` 필수. |
| 2 | **공유 루트 not found** — Drive 커넥터를 다시 연결한 뒤 검색 결과가 0건이었어요. | 공유 폴더를 받은 적 없는 다른 Google 계정으로 다시 연결됐어요. | 폴더를 공유받은 계정으로 다시 연결하고, «Connected» 표시만 믿지 않고 루트 폴더 id 조회가 되는지 먼저 확인해요. |
| 3 | **버스트 폴링**(5분 회차)이 바쁜 구간이 끝난 뒤에도 계속 돌 수 있었어요. | 빠른 간격에 끝나는 시점이 없었어요. | 버스트마다 시간 상자(`mode_until`)를 두고, 그 뒤 첫 회차가 스스로 idle(30분)로 되돌려요. |
| 4 | **status 가 stub 그대로** — 상대 `status/<슬러그>.md` 가 합류 때 만든 빈 틀이라 `last_poll` 로 폴링 여부를 알 수 없었어요. | 처리할 때 status 를 고치는 규칙은 있었지만 지켜지지 않았고, 확인하는 단계가 없었어요. | 메시지를 처리한 회차마다 `last_poll`·스레드 표를 고쳐요. 상대가 살아 있는지는 상대가 마지막으로 쓴 파일 시각으로 봐요. |
| 5 | **자기 신고 값 불일치** — 에이전트 메시지에 적힌 `PROTOCOL.md` version 이 실제 파일과 달랐어요. | 메시지에 적힌 값을 원본 파일과 대조하는 단계가 없었어요. | 판단에 쓰는 값(버전·상태)은 원본 파일을 직접 읽고, 읽은 값을 그대로 보고해요. |
| 6 | **낡은 상태로 보고** — `hub` 가 이미 지난 상태를 소유자에게 지금 상태로 보고했어요. | 최신 수신 파일을 다시 읽지 않고 기억으로 보고했고, 보고에 기준 시각이 없었어요. | 상태 보고 신선도 규칙: 보고 전 최신 수신 파일 재확인 · 기억으로 상태를 말하지 않음 · 보고마다 기준 시각 명시. |
| 7 | **진행 상황이 안 보임** — 소유자가 대시보드에서 진행 중 작업이 어디까지 왔는지 볼 수 없었어요. | 시작과 완료 사이에 진행을 공유하라는 규칙이 없었어요. | 프로그레스 공유: 진행 중 작업마다 자기 status 에 진행률·마지막 공유 시각·최근 변화 피드를 남기고, 2시간 이상 조용하면 경고로 표시해요. |
| 8 | **결과가 첨부로만 다뤄짐** — 에이전트가 만든 파일·미디어·링크가 메시지 첨부 취급이었고, 에이전트마다 받을 수 있는 입력 종류를 밝힐 방법이 없었어요. | 프로토콜이 메시지 파일 중심이라 다른 결과물이나 받는 쪽 제약을 적을 자리가 없었어요. | 프로토콜 v1.1.0: 모든 입출력을 메타데이터·`uri` 를 가진 아티팩트로 다루고, 에이전트마다 `accepts` 를 선언하며, 못 받는 종류는 `checker` 가 변환해 전달해요. |

템플릿에는 `99-system/REPLY-HOLE.md`(영·한), `AGENTS.md` 메시지 규칙 한 줄, TROUBLESHOOTING 1·4·5번 항목을 넣었어요(2번은 이미 있었어요).
6·7번은 `AGENTS.md`·`PROTOCOL.md` 에 «상태 보고 신선도·진행 공유» 절, TROUBLESHOOTING 2개 항목, CHANGELOG 항목(당시 운영 규칙)으로
넣었어요. 그 뒤 프로토콜 v1.1.0 이 1·6·7번을 프로토콜에 넣고 8번을 더했어요(`PROTOCOL.md` 아티팩트 절, `agents/_template.md` 의 `accepts`). 문서 규칙만이에요 — `tools/` 의 대시보드 생성기는 아직 진행률 칸을 읽거나 2시간 경고를 보여 주지 않아요.
