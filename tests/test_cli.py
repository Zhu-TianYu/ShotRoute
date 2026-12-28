from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from shotroute.cli import main
from shotroute.project import add_shot, create_project, load_project


class CliRouteTests(unittest.TestCase):
    def _project(self) -> Path:
        project = create_project(Path.cwd(), "route-test-" + uuid.uuid4().hex[:8])
        add_shot(project, "shot-01", "Slow push-in as the character's expression becomes serious", 5)
        return project

    def test_route_persists_recommendation_without_submission(self):
        project = self._project()
        try:
            output = io.StringIO()
            argv = ["shotroute", "shot", "route", str(project), "shot-01", "--risk", "medium", "--currency", "CNY"]
            with patch.object(sys, "argv", argv), contextlib.redirect_stdout(output):
                code = main()
            result = json.loads(output.getvalue())
            saved = load_project(project)["shots"][0]
            self.assertEqual(code, 0)
            self.assertEqual(saved["routing"]["model"], result["selected"]["model"])
            self.assertEqual(saved["attempts"], [])
            self.assertEqual(result["policy"], "short_trial_first")
        finally:
            shutil.rmtree(project)

    def test_prompt_file_survives_routing_and_is_submitted_verbatim(self):
        project = self._project()
        try:
            prompt = '  定机位，路灯映在积水里。\r\n雨滴落下；不生成文字。\r\n'
            prompt_file = project / "s02.txt"
            prompt_file.write_bytes(prompt.encode("utf-8-sig"))

            def run(*args: str) -> int:
                with patch.object(sys, "argv", ["shotroute", "shot", *args]), contextlib.redirect_stdout(io.StringIO()):
                    return main()

            with patch.dict("os.environ", {"SHOTROUTE_ALIBABA_REGION": "cn-beijing"}, clear=True), \
                 patch("shotroute.cli.alibaba.submit", return_value={"task_id": "fixture", "status": "PENDING"}) as submit, \
                 patch("shotroute.cli.bytedance.submit") as bytedance_submit, \
                 patch("shotroute.cli.alibaba.get_info", return_value={"api_version": "v1", "region": "cn-beijing", "endpoint": "fixture"}):
                self.assertEqual(run("add", str(project), "--id", "s02", "--duration", "5", "--prompt-file", str(prompt_file)), 0)
                self.assertEqual(run("route", str(project), "s02", "--risk", "low", "--audio", "silent"), 0)
                saved = load_project(project)["shots"][1]
                self.assertEqual(saved["description"], prompt)
                self.assertEqual(saved["attempts"], [])
                submit.assert_not_called()
                bytedance_submit.assert_not_called()

                self.assertEqual(run("submit", str(project), "s02"), 0)
                submit.assert_called_once_with(saved["routing"]["model"], prompt, duration=5, ratio="16:9", resolution="720P", audio=False)
                self.assertEqual(len(load_project(project)["shots"][1]["attempts"]), 1)
        finally:
            shutil.rmtree(project)

    def test_blank_prompt_file_is_rejected_without_adding_shot(self):
        project = self._project()
        try:
            prompt_file = project / "blank.txt"
            prompt_file.write_text(" \n", encoding="utf-8")
            argv = ["shotroute", "shot", "add", str(project), "--id", "s02", "--prompt-file", str(prompt_file)]
            errors = io.StringIO()
            with patch.object(sys, "argv", argv), contextlib.redirect_stderr(errors):
                self.assertEqual(main(), 2)
            self.assertIn("nonempty prompt", errors.getvalue())
            self.assertEqual(len(load_project(project)["shots"]), 1)
        finally:
            shutil.rmtree(project)

    def test_submit_and_wait_record_attempt_and_local_result(self):
        project = self._project()
        try:
            route_args = ["shotroute", "shot", "route", str(project), "shot-01", "--risk", "low"]
            with patch.object(sys, "argv", route_args), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(), 0)
            submit_output = io.StringIO()
            submit_args = ["shotroute", "shot", "submit", str(project), "shot-01"]
            with patch("shotroute.cli.alibaba.submit", return_value={"task_id": "ali-task-1", "status": "PENDING"}), \
                 patch("shotroute.cli.alibaba.get_info", return_value={"api_version": "v1", "region": "cn-beijing", "endpoint": "fixture"}), \
                 patch.object(sys, "argv", submit_args), contextlib.redirect_stdout(submit_output):
                self.assertEqual(main(), 0)
            self.assertEqual(json.loads(submit_output.getvalue())["task_id"], "ali-task-1")

            def fake_download(_url, target):
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"fixture-video")
                return target

            wait_args = ["shotroute", "shot", "wait", str(project), "shot-01", "--interval", "5", "--timeout", "1"]
            with patch("shotroute.cli.alibaba.get_task", return_value={"task_id": "ali-task-1", "status": "SUCCEEDED", "video_url": "https://fixture.invalid/result"}), \
                 patch("shotroute.cli.download_file", side_effect=fake_download), \
                 patch.object(sys, "argv", wait_args), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(), 0)
            saved = load_project(project)["shots"][0]
            self.assertEqual(saved["status"], "succeeded")
            self.assertTrue(Path(saved["result_path"]).is_file())
            self.assertEqual(saved["attempts"][0]["task_id"], "ali-task-1")
        finally:
            shutil.rmtree(project)


if __name__ == "__main__":
    unittest.main()
