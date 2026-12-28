from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from shotroute.providers.alibaba.client import _body as alibaba_body
from shotroute.providers.bytedance.client import submit as byteplus_submit
from shotroute.routing.router import assess_risk, route_shot


class RoutingTests(unittest.TestCase):
    def test_risk_classifier_marks_simple_camera_move_medium(self):
        result = assess_risk("Slow push-in as the face gradually becomes serious")
        self.assertEqual(result["level"], "medium")

    def test_risk_classifier_marks_fight_high(self):
        self.assertEqual(assess_risk("两人高速格斗，连续换位")['level'], "high")

    def test_low_risk_selects_cheapest_known_cny_model(self):
        result = route_shot("静态单人镜头", risk="low", duration=5, resolution="720P", currency="CNY")
        self.assertEqual(result["selected"]["model"], "wanx2.1-t2v-turbo")
        self.assertAlmostEqual(result["selected"]["estimated_single_attempt_cost"], 1.2)
        self.assertEqual(result["selected"]["quality_evidence"], "not_evaluated")

    def test_audio_requirement_filters_silent_models(self):
        result = route_shot("simple shot", risk="low", resolution="720P", audio_mode="with")
        self.assertNotEqual(result["selected"]["model"], "wanx2.1-t2v-turbo")
        self.assertTrue(all(item.get("audio_mode") == "with" for item in [result["selected"], *result["alternatives"]]))

    def test_mixed_currency_is_not_compared_without_explicit_fx(self):
        result = route_shot("simple shot", risk="low", resolution="720P", currency="CNY")
        self.assertTrue(any(item["model"].startswith("dreamina-seedance") for item in result["excluded"]))

    def test_explicit_fx_includes_seedance_candidate(self):
        result = route_shot("simple shot", risk="low", resolution="720P", currency="CNY", usd_to_cny=7.2)
        ids = {item["model"] for item in result["alternatives"]} | {result["selected"]["model"]}
        self.assertIn("dreamina-seedance-2-6-flash-261215", ids)

    def test_alibaba_builders_are_model_specific(self):
        wan27 = alibaba_body("wan2.7-t2v-2026-06-12", "push-in", duration=5, ratio="16:9", resolution=None, audio=True)
        self.assertEqual(wan27["parameters"]["resolution"], "1080P")
        legacy = alibaba_body("wan2.6-t2v", "push-in", duration=5, ratio="16:9", resolution="720P", audio=True)
        self.assertEqual(legacy["parameters"]["size"], "1280*720")
        happywan = alibaba_body("happywan-prime", "push-in", duration=5, ratio="16:9", resolution="4K", audio=True)
        self.assertEqual(happywan["parameters"]["resolution"], "4K")

    @patch("shotroute.providers.bytedance.client.request_json", return_value={"id": "task-123", "status": "queued"})
    def test_seedance_submit_uses_configured_key_and_model(self, request_json):
        with patch.dict(os.environ, {"SHOTROUTE_BYTEDANCE_API_KEY": "fixture-key"}, clear=False):
            response = byteplus_submit("dreamina-seedance-2-6-flash-261215", "slow push-in", duration=5, ratio="16:9", resolution="720P", audio=True)
        self.assertEqual(response["task_id"], "task-123")
        kwargs = request_json.call_args.kwargs
        self.assertEqual(kwargs["body"]["model"], "dreamina-seedance-2-6-flash-261215")
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer fixture-key")


if __name__ == "__main__":
    unittest.main()
