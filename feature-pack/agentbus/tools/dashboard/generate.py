#!/usr/bin/env python3
"""AgentBus 운영 뷰 생성기 (초안 v0, 2026-12-10).

99-system/status/*.md 와 DASHBOARD.md 를 읽어 운영 뷰 HTML 한 장을 다시 그린다.
기존 운영 뷰 HTML 의 CSS·구조를 그대로 쓴다.
표준 라이브러리만 쓴다 (python 3.8+).

사용:
  python3 generate.py --status-dir <status 폴더> --dashboard <DASHBOARD.md> --out <결과.html> [--now 2026-12-10T17:00+09:00]

입력 규칙:
  - status 폴더에는 에이전트당 파일 1개(<slug>.md). 공유 폴더에 같은 이름 사본이 여럿이면 최근 수정본만 내려받는다.
  - status 파일의 "- 키: 값" 줄을 읽는다. 한 줄에 "a: b / c: d" 처럼 여러 키가 있어도 된다.
    읽는 키: 상태, 표시 이름|display_name, 현재 작업, poll_mode, poll_interval, last_poll,
            next_check_at, inbox_pending, blocker|blocked
  - stale = poll_mode 가 scheduled 인데 last_poll 이 poll_interval(없으면 30분)의 4배보다 오래됨 (PROTOCOL 하트비트 규칙).
    manual 에이전트와 poll_mode 를 적지 않은 에이전트는 stale 로 보지 않는다(«모드 미기재» 배지).
"""
import argparse
import html
import os
import re
import sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
DEFAULT_INTERVAL = timedelta(minutes=30)
STALE_FACTOR = 4

KEY_ALIASES = {
    "상태": "state",
    "표시 이름": "display",
    "display_name": "display",
    "현재 작업": "task",
    "poll_mode": "poll_mode",
    "poll_interval": "poll_interval",
    "last_poll": "last_poll",
    "next_check_at": "next_check_at",
    "inbox_pending": "inbox_pending",
    "blocker": "blocker",
    "blocked": "blocker",
}

_TIME_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?\s*(?:([+-]\d{2}):?(\d{2})|KST)?")
_INTERVAL_RE = re.compile(r"(\d+)\s*(m|min|분|h|시간|s|초)\b")
_KEY_RE = re.compile(r"^([A-Za-z_가-힣][A-Za-z0-9_가-힣 ]{0,20}?):\s*(.*)$")


def clean(text):
    """Strip markdown emphasis/code markers."""
    return re.sub(r"[*`]", "", text or "").strip()


def parse_time(text):
    m = _TIME_RE.search(text or "")
    if not m:
        return None
    y, mo, d, h, mi, s, oh, om = m.groups()
    tz = KST
    if oh:
        sign = -1 if oh.startswith("-") else 1
        tz = timezone(sign * timedelta(hours=abs(int(oh)), minutes=int(om or 0)))
    return datetime(int(y), int(mo), int(d), int(h), int(mi), int(s or 0), tzinfo=tz)


def parse_interval(text):
    m = _INTERVAL_RE.search(clean(text))
    if not m:
        return None
    n, unit = int(m.group(1)), m.group(2)
    if unit in ("h", "시간"):
        return timedelta(hours=n)
    if unit in ("s", "초"):
        return timedelta(seconds=n)
    return timedelta(minutes=n)


def _pairs(line):
    """'키: 값 / 키2: 값2' -> [(키, 값), ...]. 키가 아닌 조각은 앞 값에 붙인다."""
    out = []
    for chunk in line.split(" / "):
        m = _KEY_RE.match(chunk.strip())
        if m and (not out or clean(m.group(1)) in KEY_ALIASES or re.match(r"^[A-Za-z_]+$", m.group(1))):
            out.append([clean(m.group(1)), m.group(2)])
        elif out:
            out[-1][1] += " / " + chunk
    return out


def parse_status(slug, text):
    raw = {}
    last_key = None
    for line in text.splitlines():
        if line.startswith("- "):
            last_key = None
            for k, v in _pairs(line[2:]):
                key = KEY_ALIASES.get(k)
                if key and key not in raw:
                    raw[key] = v
                    last_key = key
        elif line.startswith("  ") and last_key and line.strip():
            raw[last_key] += " " + line.strip()
        else:
            last_key = None
    display = clean(raw.get("display", ""))
    display = display.split("(")[0].strip() if display else ""
    blocker = clean(raw.get("blocker", ""))
    if blocker.startswith("없음") or blocker in ("-", "null"):
        blocker = ""
    pending = re.match(r"\d+", clean(raw.get("inbox_pending", "")))
    return {
        "slug": slug,
        "display": display,
        "state": clean(raw.get("state", "")) or "-",
        "task": clean(raw.get("task", "")),
        "poll_mode": clean(raw.get("poll_mode", "")).split(" ")[0] if raw.get("poll_mode") else "",
        "poll_interval": parse_interval(raw.get("poll_interval", "")),
        "last_poll": parse_time(raw.get("last_poll", "")),
        "next_check_at": clean(raw.get("next_check_at", "")),
        "inbox_pending": int(pending.group()) if pending else 0,
        "blocker": blocker,
    }


def freshness(s, now):
    if not s.get("last_poll"):
        return "none"
    if not s.get("poll_mode"):
        return "unknown"
    if s.get("poll_mode") != "scheduled":
        return "manual"
    interval = s.get("poll_interval") or DEFAULT_INTERVAL
    return "stale" if now - s["last_poll"] > interval * STALE_FACTOR else "fresh"


def _table_rows(section):
    rows = []
    for line in section.splitlines():
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|[\s\-|:]+\|$", line):
            continue
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows[1:]  # drop header


def _section(text, title):
    m = re.search(r"^##\s*" + re.escape(title) + r".*?$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def parse_dashboard(text):
    names = {}
    for row in _table_rows(_section(text, "에이전트 상태")):
        for part in row[0].split(" / "):
            part = clean(part)
            m = re.match(r"^(.+?)\(([a-z0-9-]+)\)$", part)
            if m:
                names[m.group(2)] = m.group(1).strip()
            elif re.match(r"^[a-z0-9-]+$", part):
                names[part] = part
    tasks = [[clean(c) for c in r] for r in _table_rows(_section(text, "진행 중 작업")) if any(r)]
    return names, tasks


def _ago(dt, now):
    mins = int((now - dt).total_seconds() // 60)
    if mins < 0:
        return "방금"
    if mins < 60:
        return "%d분 전" % mins
    if mins < 60 * 48:
        return "%d시간 %d분 전" % (mins // 60, mins % 60)
    return "%d일 전" % (mins // 1440)


def _fmt_interval(td):
    if not td:
        return "-"
    m = int(td.total_seconds() // 60)
    return "%dm" % m if m < 60 else "%dh" % (m // 60)


def _state_class(state):
    if state.startswith("active"):
        return "s-active"
    if state.startswith("준비") or state.startswith("ready"):
        return "s-ready"
    return "s-wait"


def _short(text, n=90):
    return text if len(text) <= n else text[: n - 1] + "…"


def render(agents, tasks, now, names):
    e = html.escape
    for a in agents:
        a["name"] = a["display"] or names.get(a["slug"]) or a["slug"]
        a["fresh"] = freshness(a, now)
    order = {"s-active": 0, "s-wait": 1, "s-ready": 2}
    agents = sorted(agents, key=lambda a: (order[_state_class(a["state"])], a["slug"]))

    n_active = sum(1 for a in agents if a["state"].startswith("active"))
    n_sched = sum(1 for a in agents if a["poll_mode"] == "scheduled")
    n_manual = sum(1 for a in agents if a["poll_mode"] == "manual")
    n_stale = sum(1 for a in agents if a["fresh"] == "stale")
    n_pending = sum(a["inbox_pending"] for a in agents)
    blocked = [a for a in agents if a["blocker"]]

    def chip(value, label, warn=False):
        return '<div class="chip%s"><b>%s</b><span>%s</span></div>' % (" warn" if warn else "", e(str(value)), e(label))

    chips = "".join([
        chip(len(agents), "등록 에이전트"),
        chip(n_active, "active"),
        chip(n_sched, "자동 확인(scheduled)"),
        chip(n_manual, "호출 시 확인(manual)"),
        chip(n_stale, "stale", warn=n_stale > 0),
        chip(n_pending, "inbox 대기 합계", warn=n_pending > 0),
        chip(len(blocked), "막힌 점", warn=bool(blocked)),
    ])

    cards = []
    for a in agents:
        badge = ""
        if a["fresh"] == "stale":
            badge = '<span class="badge stale">stale</span>'
        elif a["fresh"] == "manual":
            badge = '<span class="badge manual">manual</span>'
        elif a["fresh"] == "unknown":
            badge = '<span class="badge manual">모드 미기재</span>'
        if a["last_poll"]:
            beat = "마지막 확인 %s (%s)" % (a["last_poll"].astimezone(KST).strftime("%m-%d %H:%M"), _ago(a["last_poll"], now))
        else:
            beat = "—"
        if a["poll_mode"]:
            beat += " · %s %s" % (a["poll_mode"], _fmt_interval(a["poll_interval"]) if a["poll_interval"] else "")
        cards.append(
            '<div class="agent%s">\n  <div class="top"><span class="name">%s%s</span><span class="slug">%s</span></div>\n'
            '  <p><span class="%s"><span class="dot"></span>%s</span> %s</p>\n  <div class="beat">%s</div>\n</div>'
            % (" key" if a["state"].startswith("active") else "", e(a["name"]), badge, e(a["slug"]),
               _state_class(a["state"]), e(_short(a["state"], 24)), e(_short(a["task"] or "-")), e(beat.strip()))
        )

    if tasks:
        trs = []
        for r in tasks:
            r = (r + [""] * 7)[:7]
            nca = r[5] or '<span class="st wait">미지정</span>'
            trs.append("<tr>%s<td>%s</td><td><span class=\"st\">%s</span></td></tr>" % (
                "".join("<td>%s</td>" % (("<code>%s</code>" % e(c)) if i == 0 else e(c)) for i, c in enumerate(r[:5])),
                nca if not r[5] else e(r[5]), e(r[6])))
        task_html = "\n".join(trs)
    else:
        task_html = '<tr><td colspan="7" class="kd">DASHBOARD.md 에 표시된 진행 중 작업 없음</td></tr>'

    if blocked:
        blk = "\n".join("<li><b>%s</b>(<code>%s</code>) — %s</li>" % (e(a["name"]), e(a["slug"]), e(_short(a["blocker"], 220)))
                        for a in blocked)
    else:
        blk = "<li>막힌 점 없음</li>"

    stamp = now.astimezone(KST).strftime("%Y-%m-%d %H:%M KST")
    return TEMPLATE.format(stamp=e(stamp), chips=chips, cards="\n".join(cards), tasks=task_html, blocked=blk,
                           factor=STALE_FACTOR)


TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgentBus · 운영 뷰 (생성본)</title>
<style>
  :root{{
    --bg:#f5f7f9; --card:#ffffff; --ink:#1a2029; --muted:#6b7480;
    --line:#e2e6ea; --active:#1f7a4d; --ready:#8a919b; --wait:#a8681a; --badge:#eef1f4;
    --accent:#2b4a7a;
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--ink);word-break:keep-all;
    font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;
    line-height:1.5;-webkit-font-smoothing:antialiased}}
  .wrap{{max-width:1080px;margin:0 auto;padding:26px 20px 54px}}
  header{{display:flex;flex-wrap:wrap;align-items:baseline;gap:9px;margin-bottom:5px}}
  h1{{font-size:22px;margin:0;letter-spacing:-.02em}}
  .tag{{font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:#e6eefa;color:var(--accent)}}
  .tag.rel{{background:#e7f4ec;color:var(--active)}}
  .tag.private{{background:#fdecec;color:#a33}}
  .sub{{color:var(--muted);font-size:12.5px;margin:0 0 18px}}
  .chips{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:22px}}
  .chip{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:9px 12px;font-size:12.5px;min-width:104px}}
  .chip b{{font-size:15px;display:block;letter-spacing:-.01em}}
  .chip span{{color:var(--muted)}}
  section{{margin-bottom:24px}}
  h2{{font-size:14px;margin:0 0 10px;color:#39424f;letter-spacing:-.01em}}
  h2 em{{font-style:normal;color:var(--muted);font-weight:500;font-size:12px;margin-left:6px}}
  .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(228px,1fr));gap:10px}}
  .agent{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 13px}}
  .agent.key{{border-color:#cfdbe9;box-shadow:0 1px 0 #eaf0f7}}
  .agent .top{{display:flex;justify-content:space-between;align-items:center;gap:8px}}
  .agent .name{{font-weight:700;font-size:13.5px}}
  .agent .slug{{color:var(--muted);font-size:11px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace}}
  .agent p{{margin:7px 0 0;font-size:12px;color:#48505d;min-height:34px}}
  .agent .beat{{margin-top:6px;font-size:11px;color:var(--muted)}}
  .dot{{width:7px;height:7px;border-radius:50%;display:inline-block;margin-right:5px;vertical-align:1px}}
  .s-active{{color:var(--active)}} .s-active .dot{{background:var(--active)}}
  .s-ready{{color:var(--ready)}} .s-ready .dot{{background:var(--ready)}}
  .s-wait{{color:var(--wait)}} .s-wait .dot{{background:var(--wait)}}
  table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:12.5px}}
  th,td{{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}}
  th{{background:#fafbfc;color:#5b6470;font-weight:600;font-size:11.5px;white-space:nowrap}}
  tr:last-child td{{border-bottom:0}}
  code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:var(--accent)}}
  .kd{{color:var(--muted);font-size:11.5px}}
  .st{{font-size:11px;font-weight:700;padding:2px 7px;border-radius:6px;background:var(--badge);color:#46505d;white-space:nowrap}}
  .st.wait{{background:#fdf1e0;color:var(--wait)}} .st.done{{background:#e9f5ee;color:var(--active)}}
  .st.pend{{background:#f0f2f5;color:#5b6470}}
  ul.msg{{list-style:none;margin:0;padding:0;background:var(--card);border:1px solid var(--line);border-radius:12px}}
  ul.msg li{{display:flex;gap:10px;padding:8px 12px;border-bottom:1px solid var(--line);font-size:12.5px}}
  ul.msg li:last-child{{border-bottom:0}}
  ul.msg .id{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;color:var(--accent);min-width:152px}}
  .two{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
  @media(max-width:780px){{.two{{grid-template-columns:1fr}}}}
  .note{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-size:12.5px;color:#48505d}}
  .note ul{{margin:6px 0 0;padding-left:18px}}
  .note li{{margin:4px 0}}
  .note b{{color:#2c343f}}
  .live{{background:#f3faf6;border:1px solid #cfe6d9;border-radius:12px;padding:11px 14px;font-size:12.5px;color:#2b5a42;margin-bottom:14px}}
  .live b{{color:#1f7a4d}}
  footer{{margin-top:8px;color:var(--muted);font-size:11.5px;border-top:1px solid var(--line);padding-top:12px}}
  .badge{{font-size:10.5px;font-weight:700;padding:1px 7px;border-radius:999px;margin-left:6px;vertical-align:1px}}
  .badge.stale{{background:#fdecec;color:#a33}}
  .badge.manual{{background:#f0f2f5;color:#5b6470}}
  .chip.warn b{{color:#a33}}
  .tbl-wrap{{overflow-x:auto}}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <h1>AgentBus · 운영 뷰</h1>
    <span class="tag">자동 생성</span>
    <span class="tag private">내부 · 비공개</span>
  </header>
  <p class="sub">
    기준 시각 <b>{stamp}</b> · 출처: <code>99-system/status/*.md</code> · <code>DASHBOARD.md</code> ·
    생성기 <code>agentbus-dashboard-generator.py</code> — 손으로 고치지 않고 다시 생성합니다.
  </p>

  <div class="chips">{chips}</div>

  <section>
    <h2>에이전트 <em>카드: 이름 · 상태 · 현재 작업 · 마지막 확인 · stale = 예약 주기 {factor}배 넘게 확인 없음</em></h2>
    <div class="grid">
{cards}
    </div>
  </section>

  <section>
    <h2>진행 중 작업 <em>DASHBOARD.md 기준 · 다음 확인 시각이 없으면 «미지정»</em></h2>
    <div class="tbl-wrap"><table>
      <thead>
        <tr><th>작업</th><th>보낸 곳</th><th>다음 담당</th><th>결과 받는 곳</th><th>확인자</th><th>다음 확인</th><th>상태</th></tr>
      </thead>
      <tbody>
{tasks}
      </tbody>
    </table></div>
  </section>

  <section>
    <h2>막힌 점 <em>각 status 파일의 blocker · blocked</em></h2>
    <div class="note"><ul>
{blocked}
    </ul></div>
  </section>

  <footer>
    정적 스냅샷 · 생성 시각 {stamp}. manual 에이전트는 호출 때만 확인하므로 stale 로 표시하지 않습니다.
    빈 회차에 status 를 새로 쓰지 않는 에이전트는 실제보다 오래돼 보일 수 있습니다.
    이 화면에는 개인 연락처·회사 기밀 수치를 넣지 않습니다.
  </footer>

</div>
</body>
</html>
"""


def main(argv=None):
    p = argparse.ArgumentParser(description="AgentBus 운영 뷰 생성기")
    p.add_argument("--status-dir", required=True)
    p.add_argument("--dashboard", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--now", help="기준 시각 ISO8601 (기본: 지금, KST)")
    args = p.parse_args(argv)

    now = parse_time(args.now) if args.now else datetime.now(KST)
    if now is None:
        p.error("--now 를 읽을 수 없음: %s" % args.now)
    with open(args.dashboard, encoding="utf-8") as f:
        names, tasks = parse_dashboard(f.read())
    agents = []
    for fn in sorted(os.listdir(args.status_dir)):
        if fn.endswith(".md") and not fn.startswith((".", "_")):
            with open(os.path.join(args.status_dir, fn), encoding="utf-8") as f:
                agents.append(parse_status(fn[:-3], f.read()))
    out = render(agents, tasks, now, names)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(out)
    print("wrote %s (%d agents, %d tasks)" % (args.out, len(agents), len(tasks)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
