"""Tests for the AgentBus ops-view generator. Run: python3 -m unittest discover tools/dashboard"""
import os
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as g  # noqa: E402

KST = g.KST


class ParseTime(unittest.TestCase):
    def test_iso_with_offset(self):
        self.assertEqual(g.parse_time("2026-12-10T16:47:00+09:00"),
                         datetime(2026, 12, 10, 16, 47, tzinfo=KST))

    def test_kst_suffix(self):
        self.assertEqual(g.parse_time("2026-12-10 16:22 KST (수동, 소유자 요청)"),
                         datetime(2026, 12, 10, 16, 22, tzinfo=KST))

    def test_short_offset(self):
        self.assertEqual(g.parse_time("2026-12-10T17:15+09:00 (다음 예약 회차)"),
                         datetime(2026, 12, 10, 17, 15, tzinfo=KST))

    def test_missing(self):
        self.assertIsNone(g.parse_time("-"))
        self.assertIsNone(g.parse_time(""))


class ParseInterval(unittest.TestCase):
    def test_units(self):
        self.assertEqual(g.parse_interval("30m"), timedelta(minutes=30))
        self.assertEqual(g.parse_interval("**5m (조건 확인 포함)**"), timedelta(minutes=5))
        self.assertEqual(g.parse_interval("1h"), timedelta(hours=1))

    def test_unknown(self):
        self.assertIsNone(g.parse_interval("미정"))


class ParseStatus(unittest.TestCase):
    def test_plain_keys(self):
        s = g.parse_status("delta", "# status: delta\n\n- 상태: active\n- poll_mode: manual\n"
                           "- 현재 작업: 없음\n- last_poll: 2026-12-10 16:10 KST\n- inbox_pending: 0\n")
        self.assertEqual(s["state"], "active")
        self.assertEqual(s["poll_mode"], "manual")
        self.assertEqual(s["last_poll"], datetime(2026, 12, 10, 16, 10, tzinfo=KST))
        self.assertEqual(s["inbox_pending"], 0)

    def test_compound_line_and_markup(self):
        text = ("# status: beta (표시 이름 베타)\n\n- 표시 이름: **베타(beta)** / 슬러그: `beta`\n- 상태: active\n"
                "- 모드: idle / poll_mode: **scheduled** / poll_interval: **5m (조건 확인 포함)** / mode_until: -\n"
                "- blocker: **소유자 직접 확인 대기** — 삭제\n  이어지는 줄\n")
        s = g.parse_status("beta", text)
        self.assertEqual(s["display"], "베타")
        self.assertEqual(s["poll_mode"], "scheduled")
        self.assertEqual(s["poll_interval"], timedelta(minutes=5))
        self.assertTrue(s["blocker"].startswith("소유자 직접 확인 대기"))

    def test_display_name_key(self):
        s = g.parse_status("gamma", "- display_name: 감마(gamma)\n- 상태: 수동 연결 확인 완료\n")
        self.assertEqual(s["display"], "감마")

    def test_blocked_key_counts_as_blocker(self):
        s = g.parse_status("epsilon", "- 상태: active\n- blocked: 예약 폴링 등록 (소유자 승인 대기)\n")
        self.assertEqual(s["blocker"], "예약 폴링 등록 (소유자 승인 대기)")

    def test_blocker_none_word_is_empty(self):
        s = g.parse_status("x", "- blocker: **없음** — 해소\n")
        self.assertEqual(s["blocker"], "")


class Stale(unittest.TestCase):
    now = datetime(2026, 12, 10, 17, 0, tzinfo=KST)

    def test_scheduled_fresh(self):
        s = {"poll_mode": "scheduled", "poll_interval": timedelta(minutes=30),
             "last_poll": self.now - timedelta(minutes=90)}
        self.assertEqual(g.freshness(s, self.now), "fresh")

    def test_scheduled_stale_after_4x(self):
        s = {"poll_mode": "scheduled", "poll_interval": timedelta(minutes=5),
             "last_poll": self.now - timedelta(minutes=21)}
        self.assertEqual(g.freshness(s, self.now), "stale")

    def test_manual_never_stale(self):
        s = {"poll_mode": "manual", "poll_interval": None,
             "last_poll": self.now - timedelta(hours=5)}
        self.assertEqual(g.freshness(s, self.now), "manual")

    def test_mode_missing_is_unknown(self):
        s = {"poll_mode": "", "poll_interval": None, "last_poll": self.now - timedelta(hours=3)}
        self.assertEqual(g.freshness(s, self.now), "unknown")

    def test_never_polled(self):
        self.assertEqual(g.freshness({"poll_mode": "", "poll_interval": None, "last_poll": None}, self.now),
                         "none")


class Dashboard(unittest.TestCase):
    text = ("## 에이전트 상태\n| 에이전트 | 상태 | 현재 작업 | 마지막 하트비트 |\n|---|---|---|---|\n"
            "| 알파(alpha) | active | 인덱스 관리 | 2026-12-10 15:18 |\n"
            "| zeta / 에타(eta) | 준비됨 | - | - |\n\n"
            "## 진행 중 작업\n| 작업 id | from | worker | result_to | checker | next_check_at | 상태 |\n"
            "|---|---|---|---|---|---|---|\n| t-1 | alpha | beta | alpha | alpha | 2026-12-11 09:00 | claimed |\n")

    def test_names(self):
        names, _ = g.parse_dashboard(self.text)
        self.assertEqual(names, {"alpha": "알파", "zeta": "zeta", "eta": "에타"})

    def test_tasks(self):
        _, tasks = g.parse_dashboard(self.text)
        self.assertEqual(tasks, [["t-1", "alpha", "beta", "alpha", "alpha", "2026-12-11 09:00", "claimed"]])


class Render(unittest.TestCase):
    def test_html_escapes_and_marks_stale(self):
        now = datetime(2026, 12, 10, 17, 0, tzinfo=KST)
        agents = [g.parse_status("evil", "- 상태: active\n- 현재 작업: <script>x</script>\n"
                                 "- poll_mode: scheduled\n- poll_interval: 5m\n"
                                 "- last_poll: 2026-12-10T12:00:00+09:00\n")]
        out = g.render(agents, [], now, {})
        self.assertNotIn("<script>x", out)
        self.assertIn("stale", out)


if __name__ == "__main__":
    unittest.main()
