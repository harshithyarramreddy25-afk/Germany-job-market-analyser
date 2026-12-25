import unittest
from unittest.mock import patch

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
