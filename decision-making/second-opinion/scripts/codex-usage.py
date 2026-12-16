#!/usr/bin/env python3
"""Print the token usage and tool calls of one `codex exec` run.

usage: codex-usage.py <run.log>

Reads the session id from the run's log, finds the matching rollout file
under ~/.codex/sessions, and prints its final token totals (input, cached
input, output, reasoning) and the number of model and tool calls.
"""
import glob
import json
import os
import re
import sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
log = open(sys.argv[1], errors="replace").read()
match = re.search(r"session id:\s*([0-9a-f-]{36})", log)
if not match:
    sys.exit("no session id in the log")
session = match.group(1)
files = glob.glob(os.path.expanduser(f"~/.codex/sessions/**/rollout-*{session}.jsonl"), recursive=True)
if not files:
    sys.exit(f"no rollout file for session {session} under ~/.codex/sessions")

usage, model_calls, tool_calls = {}, 0, 0
for line in open(files[0], errors="replace"):
    try:
        payload = json.loads(line).get("payload") or {}
    except json.JSONDecodeError:
        continue
    kind = payload.get("type")
    if kind == "token_count" and payload.get("info"):
        usage = payload["info"].get("total_token_usage") or usage
        model_calls += 1
    elif kind in ("function_call", "local_shell_call", "custom_tool_call"):
        tool_calls += 1

print(f"session: {session}")
print(f"model calls: {model_calls}")
print(f"tool calls: {tool_calls}")
print(f"tokens: {usage}")
