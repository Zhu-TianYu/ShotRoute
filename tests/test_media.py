from __future__ import annotations

import base64
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
import uuid
from pathlib import Path
from shutil import rmtree
from unittest.mock import patch

from shotroute.cli import main
from shotroute.project import add_shot, create_project, load_project, save_project
from shotroute.providers import alibaba, bytedance
from shotroute.providers.common.http import ProviderError, request_json
from shotroute.providers.common.media import ImageInput

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j2bQAAAAASUVORK5CYII=")
ALI_ENV = {"SHOTROUTE_ALIBABA_API_KEY": "dummy", "SHOTROUTE_ALIBABA_WORKSPACE_ID": "fixture"}
ARK_ENV = {"SHOTROUTE_BYTEDANCE_API_KEY": "dummy"}
FIRST = ImageInput("first_frame", "https://fixture.invalid/first.png")
REF = ImageInput("reference_image", "https://fixture.invalid/prop.png")
OPTIONS = {"duration": 5, "ratio": "adaptive", "resolution": "720P", "audio": True}


class MediaCliTests(unittest.TestCase):
    def setUp(self):
        self.project = create_project(Path.cwd(), "media-test-" + uuid.uuid4().hex)
        self.assertEqual(self.project.resolve().parent, Path.cwd().resolve())
        self.addCleanup(rmtree, self.project)
        add_shot(self.project, "s02", "Continue the hand movement", 5)
        (self.project / "assets" / "shared.png").write_bytes(PNG)

    def run_shot(self, action, *args, expected=0):
        out, err = io.StringIO(), io.StringIO()
        argv = ["shotroute", "shot", action, str(self.project), "s02", *args]
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(main(), expected, err.getvalue())
        return json.loads(out.getvalue()) if out.getvalue() else err.getvalue()

    def shot(self):
        return load_project(self.project)["shots"][0]

    def source(self, multiple=False):
        add_shot(self.project, "s01", "Push the handle", 5)
        data = load_project(self.project)
        path = self.project / "results" / "take.mp4"
        path.write_bytes(b"local-video-fixture")
        data["shots"][1]["attempts"] = [{"attempt_id": "take1", "result_path": str(path)}]
        if multiple:
            data["shots"][1]["attempts"].append({"attempt_id": "take2", "result_path": str(path)})
        save_project(self.project, data)

    def test_first_frame_routing_and_alibaba_submission_preserve_separate_attempts(self):
        self.run_shot("route")  # old text-only recommendation
        self.run_shot("media", "--first-frame", "assets/shared.png")
        self.assertIsNone(self.shot()["routing"]["model"])
        with patch.dict(os.environ, ALI_ENV, clear=True), patch("shotroute.providers.alibaba.client.request_json") as http:
            http.return_value = {"output": {"task_id": "fixture"}}
            result = self.run_shot("route")
            self.assertEqual(result["input_mode"], "first_frame")
            self.assertEqual(result["selected"]["estimated_single_attempt_cost"], 3.0)
            self.assertIn("image-only", result["selected"]["price_basis"])
            self.assertTrue(any(item["estimated_single_attempt_cost"] is None for item in result["alternatives"]))
            self.assertNotIn("wan2.7-r2v", [item["model"] for item in result["alternatives"]])
            self.assertEqual(self.shot()["routing"]["ratio"], "adaptive")
            self.assertIn("choose both", self.run_shot("submit", expected=2))
            http.assert_not_called()
            attempt = self.run_shot("submit", "--provider", "alibaba", "--model", "wan3.0-video")
            self.assertEqual(attempt["options"]["input_mode"], "first_frame")
            item = http.call_args.kwargs["body"]["input"]["media"][0]
            self.assertEqual(item["type"], "first_frame")
            self.assertEqual(base64.b64decode(item["url"].split(",", 1)[1]), PNG)
            self.assertEqual(http.call_args.kwargs["body"]["input"]["prompt"], self.shot()["description"])
        self.run_shot("media", "--clear")
        self.assertNotIn("media", self.shot())
        self.assertEqual(self.shot()["attempts"][0]["options"]["media"][0]["path"], "assets/shared.png")
        self.assertTrue((self.project / "assets" / "shared.png").is_file())
        self.assertNotIn("data:image", (self.project / "project.json").read_text(encoding="utf-8"))

    def test_cut_uses_seedance_references_in_order_and_does_not_store_signed_url(self):
        self.run_shot("media", "--reference-image", "env:SCENE_URL", "--reference-image", "assets/shared.png")
        with patch.dict(os.environ, ARK_ENV, clear=True), patch("shotroute.providers.bytedance.client.request_json") as http:
            http.return_value = {"id": "fixture"}
            self.assertIn("Set SCENE_URL", self.run_shot("submit", "--provider", "bytedance", "--model", "dreamina-seedance-2-6-261215", expected=2))
            http.assert_not_called()
            with patch.dict(os.environ, {"SCENE_URL": "https://fixture.invalid/door.png?signature=private"}):
                attempt = self.run_shot("submit", "--provider", "bytedance", "--model", "dreamina-seedance-2-6-261215")
            request = http.call_args.kwargs["body"]
            self.assertEqual(request["ratio"], "16:9")
            self.assertEqual(request["omni_reference_task_type"], "reference")
            self.assertEqual([item["role"] for item in request["content"][1:]], ["reference_image", "reference_image"])
            self.assertTrue(request["content"][1]["image_url"]["url"].endswith("signature=private"))
            self.assertEqual(attempt["options"]["media"][0], {"role": "reference_image", "url_env": "SCENE_URL"})
            self.assertNotIn("signature=private", (self.project / "project.json").read_text(encoding="utf-8"))
        with patch("shotroute.cli.bytedance.get_task", return_value={
            "status": "failed", "error_code": "BadImage", "error_message": "URL: https://fixture.invalid/door.png?signature=private",
        }):
            result = self.run_shot("status")
            self.assertEqual(result["error_code"], "BadImage")
            self.assertNotIn("signature=private", result["error_message"])
            self.assertNotIn("signature=private", (self.project / "project.json").read_text(encoding="utf-8"))

    def test_partial_edit_out_and_explicit_take_are_saved(self):
        self.source(multiple=True)
        with patch("shotroute.media.shutil.which", return_value="ffmpeg"), patch("shotroute.media.subprocess.run") as run:
            self.assertIn("choose one", self.run_shot("media", "--from-shot", "s01", "--at", "2.25", expected=2))
            run.assert_not_called()

            def write_frame(cmd, **_kwargs):
                Path(cmd[-1]).write_bytes(PNG)
                return subprocess.CompletedProcess(cmd, 0)

            run.side_effect = write_frame
            result = self.run_shot("media", "--from-shot", "s01", "--attempt", "take2", "--at", "2.25")
            self.assertIn("-ss", run.call_args.args[0])
            self.assertEqual(result["media"][0]["at_seconds"], "2.25")
            self.assertEqual(result["media"][0]["from_attempt"], "take2")
            self.assertEqual(result["media"][0]["role"], "first_frame")
            result = self.run_shot("media", "--from-shot", "s01", "--attempt", "take1", "--tail", "--frame-role", "reference_image", "--reference-image", "assets/shared.png")
            self.assertNotIn("-ss", run.call_args.args[0])
            self.assertEqual(result["input_mode"], "reference_image")
            self.assertTrue(result["media"][0]["tail"])
            self.assertEqual(len(result["media"]), 2)

    def test_invalid_extraction_leaves_project_and_assets_unchanged(self):
        self.source()
        with patch("shotroute.media.shutil.which", return_value="ffmpeg"), patch("shotroute.media.subprocess.run") as run:
            self.assertIn("finite", self.run_shot("media", "--from-shot", "s01", "--at", "NaN", expected=2))
            run.assert_not_called()

            def write_partial(cmd, **_kwargs):
                Path(cmd[-1]).write_bytes(b"partial")
                return subprocess.CompletedProcess(cmd, 1)

            run.side_effect = write_partial
            self.assertIn("Could not extract", self.run_shot("media", "--from-shot", "s01", "--tail", expected=2))
        self.assertNotIn("media", self.shot())
        self.assertEqual(list((self.project / "assets" / "frames").glob("*.png")), [])

    def test_seedance_estimates_are_scoped_to_documented_example_and_currency(self):
        self.run_shot("media", "--reference-image", "assets/shared.png")
        with patch.dict(os.environ, {}, clear=True):
            result = self.run_shot("route", "--currency", "USD")
            self.assertEqual(result["selected"]["provider"], "bytedance")
            self.assertEqual(result["selected"]["estimated_single_attempt_cost"], 0.508)
            self.assertTrue(any(item.get("price_status") == "fx_required" for item in result["alternatives"]))
            result = self.run_shot("route", "--currency", "USD", "--ratio", "9:16")
            self.assertIsNone(result["selected"])
            self.assertTrue(any(item.get("price_status") == "image_mode_unverified" for item in result["alternatives"]))

    def test_combined_mode_routes_only_matching_models(self):
        self.run_shot("media", "--first-frame", "assets/shared.png", "--reference-image", "assets/shared.png")
        result = self.run_shot("route")
        self.assertEqual(result["input_mode"], "first_frame_and_reference")
        self.assertEqual(result["selected"]["model"], "wan2.7-r2v")
        self.assertEqual(result["alternatives"], [])
        self.assertEqual(self.shot()["attempts"], [])


class ProviderImageTests(unittest.TestCase):
    def test_alibaba_combination_validation_and_happywan_mode(self):
        with patch.dict(os.environ, ALI_ENV, clear=True), patch("shotroute.providers.alibaba.client.request_json") as http:
            http.return_value = {"output": {"task_id": "fixture"}}
            with self.assertRaisesRegex(ProviderError, "does not combine"):
                alibaba.submit("wan3.0-video", "prompt", **OPTIONS, images=(FIRST, REF))
            with self.assertRaisesRegex(ProviderError, "no supported image-input"):
                alibaba.submit("wan2.6-t2v", "prompt", **OPTIONS, images=(REF,))
            with self.assertRaisesRegex(ProviderError, "requires a reference image"):
                alibaba.submit("wan2.7-r2v", "prompt", **OPTIONS, images=(FIRST,))
            http.assert_not_called()
            with patch.dict(os.environ, {"SHOTROUTE_ALIBABA_REGION": "us-east-1"}):
                with self.assertRaisesRegex(ProviderError, "Beijing and Singapore"):
                    alibaba.submit("wan2.7-r2v", "prompt", **OPTIONS, images=(FIRST, REF))
            alibaba.submit("wan2.7-r2v-2026-06-12", "prompt", **{**OPTIONS, "duration": 15}, images=(FIRST, REF))
            request = http.call_args.kwargs["body"]
            self.assertNotIn("ratio", request["parameters"])
            self.assertEqual([item["type"] for item in request["input"]["media"]], ["first_frame", "reference_image"])
            alibaba.submit("happywan", "prompt", **{**OPTIONS, "ratio": "16:9"}, images=(REF,))
            self.assertEqual(http.call_args.kwargs["body"]["parameters"]["reference_task_type"], "reference")

    def test_seedance_first_frame_and_incompatible_modes(self):
        with patch.dict(os.environ, ARK_ENV, clear=True), patch("shotroute.providers.bytedance.client.request_json") as http:
            http.return_value = {"id": "fixture"}
            with self.assertRaisesRegex(ProviderError, "does not combine"):
                bytedance.submit("dreamina-seedance-2-6-261215", "prompt", **OPTIONS, images=(FIRST, REF))
            with self.assertRaisesRegex(ProviderError, "at most 10"):
                bytedance.submit("dreamina-seedance-2-5-flash-261115", "prompt", **OPTIONS, images=(REF,) * 11)
            with self.assertRaisesRegex(ProviderError, "at most 30"):
                bytedance.submit("dreamina-seedance-2-6-261215", "prompt", **OPTIONS, images=(REF,) * 31)
            with self.assertRaisesRegex(ProviderError, "at most 9"):
                bytedance.submit("dreamina-seedance-2-0-260128", "prompt", **OPTIONS, images=(REF,) * 10)
            with self.assertRaisesRegex(ProviderError, "does not support resolution"):
                bytedance.submit("dreamina-seedance-2-5-flash-261115", "prompt", **{**OPTIONS, "resolution": "4k"}, images=(REF,))
            http.assert_not_called()
            bytedance.submit("dreamina-seedance-2-6-261215", "prompt", **OPTIONS, images=(FIRST,))
            request = http.call_args.kwargs["body"]
            self.assertEqual(request["content"][1], {"type": "image_url", "image_url": {"url": FIRST.url}, "role": "first_frame"})
            self.assertNotIn("omni_reference_task_type", request)
            bytedance.submit("dreamina-seedance-2-5-flash-261115", "prompt", **OPTIONS, images=(REF,) * 10)
            self.assertEqual(len(http.call_args.kwargs["body"]["content"]), 11)

    def test_image_http_failure_does_not_render_provider_echoed_media(self):
        from urllib.error import HTTPError

        failure = HTTPError("https://fixture.invalid", 400, "bad", {}, io.BytesIO(b"data:image/png;base64,SECRET"))
        with patch("urllib.request.urlopen", side_effect=failure):
            with self.assertRaisesRegex(ProviderError, r"^HTTP 400 from provider while submitting images$"):
                request_json("https://fixture.invalid", method="POST", headers={}, redact_media=True)
