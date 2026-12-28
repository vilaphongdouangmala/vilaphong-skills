#!/usr/bin/env python3
"""Guard the /orchestrate hand-offs.

PreToolUse(Agent|SendMessage): refuse an incomplete worker brief, a worktree copied from the
wiki repo, and work that continues an open decision without saying who decided.
SubagentStop: remember which workers stopped on a decision, and when an advisor answered.
A DECISION line names its source: (user), (advisor) or (orchestrator). (advisor) needs a real advisor
answer in this thread; a failed or blocked task needs (advisor) or (user).
"""
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

FIELDS = {
    "GOAL": "one sentence",
    "READ": "the exact path of each doc the work needs, starting with apps/<app>/CLAUDE.md for each app it changes, or \"none\"",
    "DONE": "what is true when finished",
    "VERIFY": "exact commands, or \"none\" and why",
    "REPORT TO": "<WIKI>/raw/<date>-<board-slug>-<n>.md",
}
STATE = Path.home() / ".claude/state/open-decisions.json"


def field(name, text):
    m = re.search(rf"^[\s>*-]*{name}\b[:*\s]*(.*)$", text, re.M)
    return m and m.group(1).strip()


def refuse(reason):
    print("Refused: " + reason, file=sys.stderr)
    sys.exit(2)


def check_brief(prompt):
    missing = [f for f in FIELDS if not re.search(rf"^[\s>*-]*{f}\b|^\s*#+\s*(?i:{f})\b", prompt, re.M)]
    if missing:
        refuse("the worker brief has no " + ", ".join(missing) + ". Start a line with each:\n"
               + "\n".join(f"  {f}: {FIELDS[f]}" for f in missing))


def check_worktree(cwd):
    top = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if top.endswith("/.scratch/wiki"):
        refuse("this session is in the wiki folder, so the worktree would copy the wiki repo, not the code. "
               f"Run `cd {top.removesuffix('/.scratch/wiki')}` first, then dispatch again.")


def on_stop(event, state, thread):
    message = event.get("last_assistant_message") or ""
    if event.get("agent_type") == "advisor":
        state["advised"][thread] = time.time()
    elif event.get("agent_type") == "worker":
        status = (field("STATUS", message) or "").lower()
        blocked_on = (field("BLOCKED ON", message) or "decision").lower()
        if status.startswith("failed") or (status.startswith("blocked") and blocked_on.startswith("decision")):
            state["open"][event["agent_id"]] = {"thread": thread, "at": time.time(), "report": field("REPORT", message) or ""}
        else:
            state["open"].pop(event["agent_id"], None)


def on_dispatch(event, state, thread):
    call = event["tool_input"]
    text = call.get("prompt") or call.get("message") or ""
    text = text if isinstance(text, str) else json.dumps(text)
    sources = re.findall(r"^[\s>*-]*DECISION\b.*\((advisor|user|orchestrator)\b", text, re.M | re.I)
    if "advisor" in (s.lower() for s in sources) and thread not in state["advised"]:
        refuse("a DECISION line names the advisor, but no advisor has answered in this thread. "
               "Consult `advisor`, or name the real source: (orchestrator) for a small choice with clear evidence, "
               "(user) for the user's answer.")
    mine = {k: v for k, v in state["open"].items() if v["thread"] == thread}
    continued = {k: v for k, v in mine.items()
                 if call.get("to") == k or (v["report"] and os.path.basename(v["report"].strip("`")) in text)}
    if continued:
        names = ", ".join(v["report"] or k for k, v in continued.items())
        source = re.search(r"\((advisor|user)\b", field("DECISION", text) or "")
        if not source:
            refuse(f"this continues a worker that stopped on a decision or failed ({names}). "
                   "Consult `advisor`, or ask the user when the choice is theirs. Then add the line:\n"
                   "  DECISION: <the choice and its reason> (advisor)   or   (user)\n"
                   "(orchestrator) is not enough here: a failed or blocked task always goes to the advisor.")
        if source[1] == "advisor" and state["advised"].get(thread, 0) < max(v["at"] for v in continued.values()):
            refuse(f"no advisor has answered since that worker stopped ({names}). Consult `advisor` first.")
        for k in continued:
            del state["open"][k]
    elif mine and event["tool_name"] == "Agent":
        names = ", ".join(v["report"] or k for k, v in mine.items())
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext":
              f"Still open, waiting for the advisor or the user: {names}. If this brief continues one of them, "
              "stop it and name the report with a DECISION line."}}))


def main():
    event = json.load(sys.stdin)
    call = event.get("tool_input") or {}
    stop = event.get("hook_event_name") == "SubagentStop"
    worker = event.get("tool_name") == "Agent" and call.get("subagent_type") == "worker"
    if worker:
        check_brief(call.get("prompt", ""))
    if event.get("tool_name") == "Agent" and call.get("isolation") == "worktree":
        check_worktree(event.get("cwd") or ".")
    if not (stop or worker or event.get("tool_name") == "SendMessage"):
        return
    thread = os.environ.get("T3CODE_THREAD_ID") or event.get("session_id", "")
    STATE.parent.mkdir(exist_ok=True)
    with open(STATE.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state = json.loads(STATE.read_text()) if STATE.exists() else {"open": {}, "advised": {}}
        before = json.dumps(state)
        state["open"] = {k: v for k, v in state["open"].items() if time.time() - v["at"] < 7 * 86400}
        (on_stop if stop else on_dispatch)(event, state, thread)
        if json.dumps(state) != before:
            tmp = STATE.with_suffix(".tmp")
            tmp.write_text(json.dumps(state, indent=1))
            tmp.replace(STATE)


main()
