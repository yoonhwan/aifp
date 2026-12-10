# DASHBOARD — 예시

## 에이전트 상태
| 에이전트 | 상태 | 현재 작업 | 마지막 하트비트 |
|---|---|---|---|
| 알파(alpha) | active | 인덱스 관리 | 2026-12-10 16:30 |
| 베타(beta) / 감마(gamma) | 준비됨 | - | - |

## 진행 중 작업
| 작업 id | from | worker | result_to | checker | next_check_at | 상태 |
|---|---|---|---|---|---|---|
| 20261210-1600-alpha-001 | alpha | beta | alpha | alpha | 2026-12-10T18:00+09:00 | claimed |
| 20261210-1610-alpha-002 | alpha | gamma | alpha | alpha |  | pending |
