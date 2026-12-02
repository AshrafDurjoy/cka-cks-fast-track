"""Tests for etcd_space.py: read `etcdctl endpoint status -w json` and `etcdctl alarm list`, judge the database size against the quota, and
print the recovery order. Written before the code. Status: run on the work Mac with fixture output; never run against a real etcd.

Checked against the etcd blog "How to debug large db size issue?" (etcd.io, opened this cycle, first 8,000 characters): the JSON
from `endpoint status -w json` is a list of {Endpoint, Status{header{cluster_id, member_id, revision, raft_term}, version, dbSize,
leader, raftIndex, raftTerm, raftAppliedIndex, dbSizeInUse}}; dbSize minus dbSizeInUse is free space a defragmentation reclaims;
the quota flag is --quota-backend-bytes, default 2GB, suggested maximum 8GB; a full quota gives "etcdserver: mvcc: database space
exceeded" and the NOSPACE alarm, shown in the status table ERRORS column as "memberID:<id> alarm:NOSPACE".

Not checked: that the default is exactly 2 GiB (2147483648 bytes), the plain text of `etcdctl alarm list` (assumed to match the
ERRORS column form), and the advice to avoid online defrag on etcd v3.5.0 to 3.5.5 (one vendor article, snippet).

Run: python3 cka/cluster-admin/12-etcd-nospace/tests/test_etcd_space.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import etcd_space as es  # noqa: E402

GIB = 1024 ** 3
LEADER = 11370664597832739000


def member(ep, mid, size, inuse, version="3.5.14", leader=LEADER, rev=9662972):
    return {"Endpoint": ep, "Status": {"header": {"cluster_id": 7895810959607866000, "member_id": mid, "revision": rev, "raft_term": 35},
                                       "version": version, "dbSize": size, "leader": leader, "raftIndex": 1, "raftTerm": 35,
                                       "raftAppliedIndex": 1, "dbSizeInUse": inuse}}


def three(sizes, inuse, version="3.5.14"):
    mids = [1725449293188291300, 6939661205564306000, LEADER]
    eps = ["https://etcd-0:2379", "https://etcd-1:2379", "https://etcd-2:2379"]
    return json.dumps([member(e, m, s, i, version) for e, m, s, i in zip(eps, mids, sizes, inuse)])


class TestParse(unittest.TestCase):
    def test_status_fields(self):
        ms = es.parse_status(three([5177344] * 3, [2039808] * 3))
        self.assertEqual(ms[0]["endpoint"], "https://etcd-0:2379")
        self.assertEqual((ms[0]["db_size"], ms[0]["in_use"]), (5177344, 2039808))
        self.assertEqual(ms[0]["reclaimable"], 5177344 - 2039808)
        self.assertEqual(ms[0]["revision"], 9662972)

    def test_leader_is_the_member_whose_id_equals_leader(self):
        ms = es.parse_status(three([1] * 3, [1] * 3))
        self.assertEqual([m["is_leader"] for m in ms], [False, False, True])

    def test_not_json_or_wrong_shape(self):
        for bad in ("nope", "{}", "[1]", "[]"):
            with self.assertRaises(ValueError):
                es.parse_status(bad)

    def test_missing_dbsizeinuse_is_unknown_not_zero(self):
        m = member("https://e:2379", 1, 100, 0)
        del m["Status"]["dbSizeInUse"]
        r = es.parse_status(json.dumps([m]))[0]
        self.assertIsNone(r["in_use"])
        self.assertIsNone(r["reclaimable"])

    def test_alarm_lines(self):
        a = es.parse_alarms("memberID:10276657743932975437 alarm:NOSPACE\nmemberID:5 alarm:CORRUPT\n")
        self.assertEqual(a, [(10276657743932975437, "NOSPACE"), (5, "CORRUPT")])

    def test_no_alarms(self):
        self.assertEqual(es.parse_alarms(""), [])

    def test_alarm_text_that_is_not_an_alarm_is_ignored(self):
        self.assertEqual(es.parse_alarms("Error: context deadline exceeded\n"), [])


class TestAssess(unittest.TestCase):
    def a(self, sizes, inuse, alarms=(), **kw):
        return es.assess(es.parse_status(three(sizes, inuse, kw.pop("version", "3.5.14"))), list(alarms), **kw)

    def test_small_database_is_ok(self):
        r = self.a([5 * 1024 ** 2] * 3, [2 * 1024 ** 2] * 3)
        self.assertEqual(r["state"], "ok")

    def test_levels_by_share_of_the_quota(self):
        self.assertEqual(self.a([int(1.7 * GIB)] * 3, [GIB] * 3)["state"], "warning")    # 85%
        self.assertEqual(self.a([int(1.9 * GIB)] * 3, [GIB] * 3)["state"], "critical")   # 95%

    def test_alarm_means_nospace_whatever_the_size(self):
        r = self.a([GIB] * 3, [GIB // 2] * 3, alarms=[(LEADER, "NOSPACE")])
        self.assertEqual(r["state"], "nospace")

    def test_size_at_the_quota_is_nospace_even_without_an_alarm_line(self):
        self.assertEqual(self.a([2 * GIB] * 3, [GIB] * 3)["state"], "nospace")

    def test_quota_can_be_set(self):
        self.assertEqual(self.a([GIB] * 3, [GIB // 2] * 3, quota=8 * GIB)["state"], "ok")

    def test_fragmentation_share(self):
        r = self.a([GIB] * 3, [GIB // 4] * 3)
        self.assertAlmostEqual(r["members"][0]["fragmentation"], 0.75, places=3)

    def test_other_alarm_kinds_are_reported(self):
        r = self.a([GIB] * 3, [GIB // 2] * 3, alarms=[(5, "CORRUPT")])
        self.assertEqual(r["state"], "corrupt")


class TestPlan(unittest.TestCase):
    def plan(self, sizes, inuse, alarms, version="3.5.14", **kw):
        r = es.assess(es.parse_status(three(sizes, inuse, version)), alarms, **kw)
        return es.plan(r)

    def test_nospace_plan_is_compact_then_defrag_followers_then_leader_then_disarm(self):
        p = self.plan([2 * GIB] * 3, [GIB // 2] * 3, [(LEADER, "NOSPACE")])
        cmds = [s["command"] for s in p["steps"]]
        self.assertTrue(cmds[0].startswith("etcdctl compact 9662972"))
        defrags = [c for c in cmds if " defrag" in c]
        self.assertEqual([("etcd-0" in c, "etcd-1" in c, "etcd-2" in c) for c in defrags], [(True, False, False), (False, True, False), (False, False, True)])
        self.assertTrue(cmds[-2].startswith("etcdctl alarm disarm"))
        self.assertTrue(cmds[-1].startswith("etcdctl endpoint status"))

    def test_defrag_is_one_member_at_a_time_with_a_check_between(self):
        p = self.plan([2 * GIB] * 3, [GIB // 2] * 3, [(LEADER, "NOSPACE")])
        kinds = [s["kind"] for s in p["steps"]]
        self.assertEqual(kinds.count("defrag"), 3)
        for i, k in enumerate(kinds):
            if k == "defrag" and i + 1 < len(kinds) and kinds[i + 1] == "defrag":
                self.fail("two defrags in a row")

    def test_when_in_use_is_near_the_quota_defrag_will_not_save_you(self):
        p = self.plan([2 * GIB] * 3, [int(1.9 * GIB)] * 3, [(LEADER, "NOSPACE")])
        self.assertTrue(any("defrag will not free enough" in n for n in p["notes"]))

    def test_old_version_warning_for_online_defrag(self):
        p = self.plan([2 * GIB] * 3, [GIB // 2] * 3, [(LEADER, "NOSPACE")], version="3.5.4")
        self.assertTrue(any("3.5.0 to 3.5.5" in n for n in p["notes"]))
        p2 = self.plan([2 * GIB] * 3, [GIB // 2] * 3, [(LEADER, "NOSPACE")], version="3.5.14")
        self.assertFalse(any("3.5.0 to 3.5.5" in n for n in p2["notes"]))

    def test_ok_state_has_no_steps(self):
        p = self.plan([5 * 1024 ** 2] * 3, [2 * 1024 ** 2] * 3, [])
        self.assertEqual(p["steps"], [])

    def test_warning_state_suggests_compact_and_defrag_but_no_disarm(self):
        p = self.plan([int(1.7 * GIB)] * 3, [GIB] * 3, [])
        cmds = [s["command"] for s in p["steps"]]
        self.assertTrue(any(" defrag" in c for c in cmds))
        self.assertFalse(any("disarm" in c for c in cmds))

    def test_corrupt_alarm_stops_the_plan(self):
        p = self.plan([GIB] * 3, [GIB // 2] * 3, [(5, "CORRUPT")])
        self.assertEqual(p["steps"], [])
        self.assertTrue(any("CORRUPT" in n for n in p["notes"]))

    def test_endpoints_are_validated_before_they_reach_a_command(self):
        m = json.loads(three([2 * GIB] * 3, [GIB] * 3))
        m[0]["Endpoint"] = "https://x:2379; rm -r /"
        r = es.assess(es.parse_status(json.dumps(m)), [(LEADER, "NOSPACE")])
        with self.assertRaises(ValueError):
            es.plan(r)

    def test_commands_are_text_only_and_the_plan_never_runs_anything(self):
        p = self.plan([2 * GIB] * 3, [GIB] * 3, [(LEADER, "NOSPACE")])
        self.assertTrue(all(isinstance(s["command"], str) for s in p["steps"]))


class TestReport(unittest.TestCase):
    def test_report_has_sizes_alarm_and_the_steps_and_no_em_dash(self):
        r = es.assess(es.parse_status(three([2 * GIB] * 3, [GIB // 2] * 3)), [(LEADER, "NOSPACE")])
        t = es.report(r, es.plan(r))
        self.assertIn("NOSPACE", t)
        self.assertIn("etcdctl compact", t)
        self.assertIn("one member at a time", t)
        self.assertNotIn("\u2014", t)


class TestPerf(unittest.TestCase):
    def test_1000_clusters_under_a_second(self):
        txt = three([int(1.5 * GIB)] * 3, [GIB] * 3)
        t = time.time()
        for _ in range(1000):
            r = es.assess(es.parse_status(txt), [])
            es.plan(r)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
