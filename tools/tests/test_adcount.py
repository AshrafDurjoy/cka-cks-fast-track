import unittest

from tools import adcount

AD_ENTERPRISE = """---
category: enterprise-ai
title: Senior Platform Engineer
---
We run EKS with Terraform and ArgoCD. Experience with AWS Control Tower and
landing zones is essential. You will enable generative AI workloads on Bedrock.
"""

AD_PLATFORM = """---
category: ai-platform
title: ML Platform Engineer
---
Kubernetes, GPU scheduling, KServe or vLLM, Python, Prometheus and Grafana.
"""


class AdcountTest(unittest.TestCase):
    def test_parse_front_matter(self):
        meta, body = adcount.parse_ad(AD_ENTERPRISE)
        self.assertEqual(meta["category"], "enterprise-ai")
        self.assertIn("EKS", body)

    def test_skills_detected_with_synonyms_and_case(self):
        _, body = adcount.parse_ad(AD_ENTERPRISE)
        skills = adcount.detect_skills(body)
        for s in ["Kubernetes", "Terraform", "GitOps", "Landing zone", "AI services", "AWS"]:
            self.assertIn(s, skills)
        self.assertNotIn("GPU", skills)

    def test_word_boundaries(self):
        self.assertNotIn("Go", adcount.detect_skills("Good governance"))
        self.assertIn("Go", adcount.detect_skills("Written in Go and Python"))

    def test_tally_by_category(self):
        table = adcount.tally([adcount.parse_ad(AD_ENTERPRISE), adcount.parse_ad(AD_PLATFORM)])
        self.assertEqual(table["Kubernetes"], {"enterprise-ai": 1, "ai-platform": 1, "total": 2})
        self.assertEqual(table["GPU"]["total"], 1)

    def test_landing_zone_plus_ai(self):
        ads = [adcount.parse_ad(AD_ENTERPRISE), adcount.parse_ad(AD_PLATFORM)]
        self.assertEqual(adcount.landing_zone_plus_ai(ads), 1)

    def test_unknown_category_rejected(self):
        with self.assertRaises(ValueError):
            adcount.parse_ad("---\ncategory: nope\n---\ntext")


if __name__ == "__main__":
    unittest.main()
