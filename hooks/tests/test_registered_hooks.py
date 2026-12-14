"""Start every hook hooks.json registers, against the installed claude-prompts.

A claude-prompts release merges itself into this repository, so a hook that imports a shared
module the release no longer ships must fail here.

Needs `npm ci` first. Run: python3 -m unittest discover -s hooks/tests
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]


def registered_hooks() -> list[tuple[str, str]]:
    """Every (event, script) pair hooks.json starts."""
    events = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    return [
        (event, re.split(r"[/}]", hook["command"])[-1])
        for event, matchers in events.items()
        for matcher in matchers
        for hook in matcher["hooks"]
    ]


class RegisteredHooks(unittest.TestCase):
    def test_every_registered_hook_starts(self):
        hooks = registered_hooks()
        self.assertIn(("BeforeTool", "gate-enforce.py"), hooks)
        for event, script in hooks:
            with self.subTest(event=event, script=script), tempfile.TemporaryDirectory() as workspace:
                result = subprocess.run(
                    [sys.executable, str(HOOKS / script)],
                    input=json.dumps({"hook_event_name": event, "session_id": "s1", "prompt": "hello"}),
                    capture_output=True,
                    text=True,
                    timeout=20,
                    env={**os.environ, "MCP_WORKSPACE": workspace},
                )
                self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
