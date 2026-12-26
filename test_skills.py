import unittest
from unittest.mock import Mock, patch

from src.skills import count_skills, main


class SkillTests(unittest.TestCase):
    def test_count_once_per_posting_with_text(self):
        job = {"id": "a", "country": "DE", "description_text": "Python, python, NoSQL"}
        jobs = [job, job, dict(job, id="b", description_text="SQL and Power BI"),
                dict(job, id="c", description_text=None), dict(job, id="d", country="US")]
        self.assertEqual(count_skills(jobs, "DE"), (2, {"Python": 1, "SQL": 1, "Power BI": 1}))

    @patch.dict("os.environ", THEJOBSAPI_KEY="test")
    @patch("src.skills.requests.get")
    @patch("builtins.print")
    def test_only_germany_uses_the_key(self, output, get):
        get.return_value.json.return_value = {"jobs": [], "sample": {"size": 500}}
        with patch("sys.argv", ["skills.py"]):
            main()
        self.assertEqual(get.call_args.args[0], "https://api.thejobsapi.com/v1/demo/jobs")
        self.assertEqual(get.call_args.kwargs["headers"], {})
        with patch("sys.argv", ["skills.py", "--germany"]):
            main()
        self.assertEqual(get.call_args.args[0], "https://api.thejobsapi.com/v1/jobs")
        self.assertEqual(get.call_args.kwargs["headers"], {"Authorization": "Bearer test"})
        self.assertEqual(get.call_args.kwargs["params"]["country"], "DE")
        self.assertEqual(get.call_args.kwargs["params"]["description"], "text")

    @patch("src.skills.time.sleep")
    @patch("src.skills.requests.get")
    def test_ba_uses_unique_matching_references_and_public_text(self, get, sleep):
        from src.skills import ba_jobs
        url = "https://www.arbeitsagentur.de/jobsuche/jobdetail/abc"
        search = Mock()
        search.json.return_value = {"ergebnisliste": [{"referenznummer": "abc"}, {"referenznummer": "xyz"}]}
        detail = Mock(status_code=200)
        get.side_effect = [search, detail]
        detail.content = f"""
        <script type="application/ld+json">{{"@type":"BreadcrumbList"}}</script>
        <script type="application/ld+json">{{"@type":"JobPosting",
          "url":"{url}", "description":"<p>SQL</p>SQL and Python"}}</script>""".encode()
        self.assertEqual(count_skills(ba_jobs("Data Scientist", 1), "DE"),
                         (1, {"SQL": 1, "Python": 1}))
        self.assertEqual(get.call_args_list[0].kwargs["params"]["was"], "Data Scientist")
        get.assert_called_with(url, timeout=30)
        sleep.assert_called_once_with(1)

    @patch("src.skills.time.sleep")
    @patch("src.skills.requests.get")
    def test_ba_skips_expired_and_mismatched_postings(self, get, sleep):
        from src.skills import ba_jobs
        search = Mock()
        search.json.return_value = {"ergebnisliste": [{"referenznummer": ref} for ref in ("a", "a", "b")]}
        get.side_effect = [search, Mock(status_code=410), Mock(status_code=200, content=b"""
            <script type="application/ld+json">{"@type":"JobPosting",
            "url":"other","description":"Python"}</script>""")]
        self.assertEqual(count_skills(ba_jobs("SQL", 3), "DE"), (0, {}))
        self.assertEqual(sleep.call_count, 2)
