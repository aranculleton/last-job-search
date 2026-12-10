"""A closed posting is claimed only on its own top card, never on a neighbour's."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import still_open as so  # noqa: E402

PAD = "<p>" + "Job description text. " * 200 + "</p>"


def _tracker_check(case, url):
    """still_open.check over a one-row tracker whose drafted row links to `url`."""
    import csv
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="",
                                     encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["date", "company", "role", "status", "source"])
        w.writeheader()
        w.writerow({"date": "2026-10-01", "company": "Kestrel Mutual",
                    "role": "Data Analyst", "status": "drafted", "source": url})
    case.addCleanup(Path(fh.name).unlink)
    (row,) = so.check({"drafted"}, fh.name)
    return row


class Verdicts(unittest.TestCase):
    def test_the_top_card_saying_closed_is_closed(self):
        html = ('<div class="top-card-layout__entity-info">Data Analyst</div>'
                '<figure>No longer accepting applications</figure>' + PAD)
        self.assertEqual(so.verdict(html), "closed")

    def test_a_similar_job_rail_saying_closed_is_not_this_posting(self):
        html = ('<div class="top-card-layout">Data Analyst</div>' + PAD + PAD + PAD +
                '<section><h2>Similar jobs</h2><li>No longer accepting applications</li></section>')
        self.assertEqual(so.verdict(html), "open")

    def test_nothing_fetched_is_unknown_never_closed(self):
        self.assertEqual(so.verdict(""), "unknown")

    def test_the_ways_a_board_says_a_posting_is_gone_are_closed(self):
        """These read as open (the maintainer's computer chat, 2026-12-09)."""
        for said in ("This job posting is no longer available.",
                     "The position is no longer open.",
                     "The job you are looking for is no longer open."):
            html = "<html><h1>Data Analyst</h1><p>" + said + "</p>" + PAD + "</html>"
            self.assertEqual(so.verdict(html), "closed", said)


class TheSitesAnswerIsRead(unittest.TestCase):
    """An error page over 2,000 characters read as open, whatever the site answered (the
    maintainer's computer chat, 2026-12-09). Not found and gone are closed; any other
    refusal says nothing about the posting."""

    PAGE = "<html><h1>Sorry</h1>" + PAD + "</html>"

    def test_not_found_and_gone_are_closed(self):
        for code in (404, 410):
            self.assertEqual(so.verdict(self.PAGE, code), "closed", code)
            self.assertEqual(so.verdict("", code), "closed", code)

    def test_any_other_refusal_is_unknown(self):
        for code in (403, 429, 500, 503):
            self.assertEqual(so.verdict(self.PAGE, code), "unknown", code)

    def test_a_page_the_site_served_is_read_as_before(self):
        self.assertEqual(so.verdict(self.PAGE, 200), "open")

    def test_the_tracker_check_hears_the_answer(self):
        answers = {"https://careers.example.com/jobs/12": 404,
                   "https://careers.example.com/jobs/13": 429}
        real = (so.subprocess.run, so.robots_check.gate, so.portals.is_enabled)

        def curl(cmd, **kw):
            code = answers[cmd[-1]]
            trailer = (cmd[cmd.index("-w") + 1].replace("%{http_code}", str(code))
                       .replace("%{redirect_url}", ""))
            return so.subprocess.CompletedProcess(cmd, 0, self.PAGE + trailer, "")
        so.subprocess.run = curl
        so.robots_check.gate = lambda url: (0, "ALLOWED")
        so.portals.is_enabled = lambda name: True
        so._LAST.clear()
        try:
            got = {url: _tracker_check(self, url) for url in answers}
        finally:
            so.subprocess.run, so.robots_check.gate, so.portals.is_enabled = real
        gone, slow = got.values()
        self.assertEqual((gone["verdict"], gone["why"]), ("closed", "the posting's page is gone"))
        self.assertEqual(slow["verdict"], "unknown")
        self.assertIn("would not show the page", slow["why"])


class AsksTheWayTheAppAsks(unittest.TestCase):
    """It fetched every page as a browser, to portals the person had switched off,
    and past robots.txt. Each gate now says no as `unknown`, with the reason."""

    URL = "https://www.linkedin.com/jobs/view/4100000123"

    def setUp(self):
        self.calls = []
        self._real = (so.subprocess.run, so.robots_check.gate, so.portals.is_enabled)

        def curl(cmd, **kw):
            self.calls.append(cmd)
            return so.subprocess.CompletedProcess(cmd, 0, "<html>" + PAD + "</html>", "")
        so.subprocess.run = curl
        so.robots_check.gate = lambda url: (0, "ALLOWED")
        so.portals.is_enabled = lambda name: True

    def tearDown(self):
        so.subprocess.run, so.robots_check.gate, so.portals.is_enabled = self._real

    def _check(self, url):
        return _tracker_check(self, url)

    def test_a_portal_switched_off_is_sent_nothing(self):
        so.portals.is_enabled = lambda name: name != "linkedin-search"
        row = self._check(self.URL)
        self.assertEqual((row["verdict"], self.calls), ("unknown", []))
        self.assertIn("linkedin-search is switched off", row["why"])

    def test_a_page_robots_txt_disallows_is_not_fetched(self):
        so.robots_check.gate = lambda url: (1, "DISALLOWED for * - do not retry")
        row = self._check("https://careers.example.com/jobs/12")
        self.assertEqual((row["verdict"], self.calls), ("unknown", []))
        self.assertIn("robots.txt", row["why"])

    def test_it_asks_as_itself(self):
        row = self._check("https://careers.example.com/jobs/12")
        self.assertEqual(row["verdict"], "open")
        ua = self.calls[0][self.calls[0].index("-A") + 1]
        self.assertNotIn("Mozilla", ua)
        self.assertIn("last-job-search", ua)

    def test_a_portals_crawl_delay_is_kept(self):
        real = so.portals.crawl_delay, so.portal_of
        so.portals.crawl_delay = lambda name: 5.0
        so.portal_of = lambda url: "cityboard-search"
        try:
            waits, now = [], [100.0]
            so._LAST.clear()
            so.pace("https://cityboard.example/jobs/1", sleep=waits.append, clock=lambda: now[0])
            now[0] += 1
            so.pace("https://cityboard.example/jobs/2", sleep=waits.append, clock=lambda: now[0])
            self.assertEqual(waits, [4.0])
        finally:
            so.portals.crawl_delay, so.portal_of = real


class ARedirectIsCheckedToo(unittest.TestCase):
    """`curl -L` followed a redirect wherever it went, past the gates checked for the first
    address only: to a portal switched off, or a path robots.txt disallows."""

    PAGES = {"https://careers.example.com/jobs/12": (302, "", "https://jobs.example.org/7"),
             "https://jobs.example.org/7": (302, "", "https://www.linkedin.com/jobs/view/4100000123"),
             "https://www.linkedin.com/jobs/view/4100000123": (200, "<html>LinkedIn" + PAD, ""),
             "https://careers.example.com/jobs/13": (301, "", "https://careers.example.com/j/13"),
             "https://careers.example.com/j/13": (200, "<html>" + PAD + "</html>", "")}

    def setUp(self):
        self.asked = []
        self._real = (so.subprocess.run, so.robots_check.gate, so.portals.is_enabled)

        def curl(cmd, **kw):
            """Answers the way curl does: -L follows every redirect itself, and -w writes
            its trailer after the page."""
            url = cmd[-1]
            follows = any(a.startswith("-") and not a.startswith("--") and "L" in a for a in cmd)
            while True:
                self.asked.append(url)
                code, page, then = self.PAGES[url]
                if follows and then:
                    url = then
                    continue
                break
            if "-w" in cmd:
                page += (cmd[cmd.index("-w") + 1].replace("%{http_code}", str(code))
                         .replace("%{redirect_url}", then))
            return so.subprocess.CompletedProcess(cmd, 0, page, "")
        so.subprocess.run = curl
        so.robots_check.gate = lambda url: (0, "ALLOWED")
        so.portals.is_enabled = lambda name: name != "linkedin-search"
        so._LAST.clear()

    def tearDown(self):
        so.subprocess.run, so.robots_check.gate, so.portals.is_enabled = self._real

    def test_a_redirect_to_a_portal_switched_off_is_not_followed(self):
        self.assertEqual(so.fetch("https://careers.example.com/jobs/12"), "")
        self.assertNotIn("https://www.linkedin.com/jobs/view/4100000123", self.asked)

    def test_a_redirect_the_gates_allow_is_followed(self):
        self.assertEqual(so.fetch("https://careers.example.com/jobs/13"), "<html>" + PAD + "</html>")
        self.assertEqual(self.asked, ["https://careers.example.com/jobs/13",
                                      "https://careers.example.com/j/13"])


if __name__ == "__main__":
    unittest.main()
