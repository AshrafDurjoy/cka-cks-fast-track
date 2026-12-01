"""Tests for tagaudit, promq, alertsink and retry. Written before the modules. Status: not run."""

import unittest

from tools.python import alertsink, promq, retry, tagaudit


class TagAudit(unittest.TestCase):
    data = {
        "ResourceTagMappingList": [
            {"ResourceARN": "arn:aws:ec2:eu-west-2:111111111111:instance/i-1",
             "Tags": [{"Key": "CostCentre", "Value": "ml"}, {"Key": "Owner", "Value": "a"}]},
            {"ResourceARN": "arn:aws:ec2:eu-west-2:111111111111:instance/i-2",
             "Tags": [{"Key": "Owner", "Value": "b"}]},
            {"ResourceARN": "arn:aws:s3:::bucket-3", "Tags": []},
        ]
    }

    def test_reports_missing_tags_per_resource(self):
        out = tagaudit.missing_tags(self.data, ["CostCentre", "Owner"])
        self.assertEqual(out, {
            "arn:aws:ec2:eu-west-2:111111111111:instance/i-2": ["CostCentre"],
            "arn:aws:s3:::bucket-3": ["CostCentre", "Owner"],
        })

    def test_empty_value_counts_as_missing(self):
        data = {"ResourceTagMappingList": [{"ResourceARN": "x", "Tags": [{"Key": "Owner", "Value": ""}]}]}
        self.assertEqual(tagaudit.missing_tags(data, ["Owner"]), {"x": ["Owner"]})

    def test_exit_code(self):
        self.assertEqual(tagaudit.exit_code({}), 0)
        self.assertEqual(tagaudit.exit_code({"x": ["Owner"]}), 1)


class PromQ(unittest.TestCase):
    def test_query_url_is_encoded(self):
        url = promq.query_url("http://127.0.0.1:9090", 'up{job="api"}')
        self.assertEqual(url, "http://127.0.0.1:9090/api/v1/query?query=up%7Bjob%3D%22api%22%7D")

    def test_parse_vector(self):
        resp = {"status": "success", "data": {"resultType": "vector", "result": [
            {"metric": {"instance": "a"}, "value": [1700000000, "1"]},
            {"metric": {"instance": "b"}, "value": [1700000000, "0"]},
        ]}}
        self.assertEqual(promq.parse_vector(resp), [({"instance": "a"}, 1.0), ({"instance": "b"}, 0.0)])

    def test_parse_error_raises(self):
        with self.assertRaises(RuntimeError):
            promq.parse_vector({"status": "error", "error": "bad query"})

    def test_firing_alerts(self):
        resp = {"status": "success", "data": {"alerts": [
            {"labels": {"alertname": "GPUIdle"}, "state": "firing"},
            {"labels": {"alertname": "Other"}, "state": "pending"},
        ]}}
        self.assertEqual(promq.firing_alerts(resp), ["GPUIdle"])


class AlertSink(unittest.TestCase):
    def test_summary_lines(self):
        payload = {"status": "firing", "alerts": [
            {"status": "firing", "labels": {"alertname": "PodCrashLooping", "namespace": "ml", "severity": "page"},
             "annotations": {"summary": "model pod restarting"}},
        ]}
        self.assertEqual(alertsink.summarise(payload), ["[firing] page PodCrashLooping ml: model pod restarting"])

    def test_missing_fields_do_not_crash(self):
        self.assertEqual(alertsink.summarise({"alerts": [{"labels": {}}]}), ["[unknown] none unnamed -: "])


class Retry(unittest.TestCase):
    def test_returns_first_success(self):
        calls = []

        def flaky():
            calls.append(1)
            if len(calls) < 3:
                raise ConnectionError("down")
            return "ok"

        sleeps = []
        self.assertEqual(retry.with_backoff(flaky, attempts=5, base=0.1, sleep=sleeps.append), "ok")
        self.assertEqual(sleeps, [0.1, 0.2])

    def test_raises_after_last_attempt(self):
        def always():
            raise TimeoutError("slow")

        with self.assertRaises(TimeoutError):
            retry.with_backoff(always, attempts=2, base=0.1, sleep=lambda s: None)


if __name__ == "__main__":
    unittest.main()
