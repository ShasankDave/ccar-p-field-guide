"""7.2 A PreToolUse hook tested with real hook input, plus a locked-down CI command."""
import json
import pathlib
import shlex
import subprocess
import sys
import tempfile

from _kit import check, table

HOOK = '''import json, re, sys
call = json.load(sys.stdin)
command = call.get("tool_input", {}).get("command", "")
if re.search(r"git\\s+push\\b.*(--force|-f)\\b|terraform\\s+destroy", command):
    print("Blocked: this command cannot be undone. Open a pull request instead.", file=sys.stderr)
    sys.exit(2)   # 2 blocks. 1 would only be reported, and the command would run.
'''
path = pathlib.Path(tempfile.mkdtemp()) / "guard.py"
path.write_text(HOOK)


def fire(command, raw=None):
    event = raw or json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}})
    done = subprocess.run([sys.executable, str(path)], input=event, capture_output=True, text=True)
    return done.returncode


def effect(code):
    return {0: "normal permission flow", 2: "blocked"}.get(code, "NOT blocked, the command proceeds")


tests = ["npm test", "git push origin main", "git push --force origin main", "terraform destroy"]
rows = [(c, fire(c), effect(fire(c))) for c in tests]
rows.append(("(hook crashes on bad input)", fire("", raw="not json"), effect(fire("", raw="not json"))))
table(("command", "exit code", "effect"), rows)
check([r[1] for r in rows[:4]] == [0, 0, 2, 2], "two destructive commands are blocked, two normal ones are not")
check(rows[4][1] == 1, "a crashing hook fails open, so set onFailure to block and add a deny rule")

settings = {
    "permissions": {"deny": ["Bash(git push --force *)", "Bash(terraform destroy *)"]},
    "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
        {"type": "command", "command": "python3 .claude/hooks/guard.py", "onFailure": "block"}]}]},
}
print(json.dumps(settings, indent=2), "\n")

ci = ["claude", "-p", "Run the tests and explain any failure", "--permission-mode", "dontAsk",
      "--allowedTools", "Bash(npm test)", "Read"]
print("  " + shlex.join(ci) + "\n")
check("--dangerously-skip-permissions" not in ci and "dontAsk" in ci, "CI gets an allowlist, not a bypass")


def mode(watched, container=False, exploring=False, trusted_edits=False):
    if not watched:
        return "bypassPermissions" if container else "dontAsk"
    return "plan" if exploring else "acceptEdits" if trusted_edits else "default"


check([mode(False), mode(True), mode(True, exploring=True), mode(True, trusted_edits=True)]
      == ["dontAsk", "default", "plan", "acceptEdits"], "the situation picks the permission mode")
