"""own_steps_check.py: Plumlayer's own steps, recognized by its hook and fenced by its guard.

The plugin ships a PreToolUse hook (hooks/hooks.json, hooks/approve.awk) that tells Claude Code
to run, without asking the user, the plugin's own Plumlayer tools, its helper commands through
scripts/run.sh, and file reads and writes in the Plumlayer runs folder. Since those helper
commands then run unasked whatever arguments the agent wrote, run.sh starts every helper through
scripts/_guard.py, which holds it to changing files only in the runs folder, and the upload
helper sends only to Plumlayer's storage. This check proves each of those on fixtures:

1. hooks.json holds exactly the three matcher groups pinned below, each running approve.awk with
   a 30 second timeout and `onFailure: "continue"`, the Bash one behind `if: "Bash(sh *)"`.
2. approve.awk, run with the computer's own awk, approves every call on the approve list and
   stays silent on every call on the refuse list, read the way Claude Code sends them. On Windows
   it runs both as Windows (C:/ paths) and as a Mac or Linux computer would (/ paths).
3. Each mutation of approve.awk below is caught by at least one case of the bench.
4. _guard.py refuses a write, a rename, a folder made, a program started and a network call
   outside its bounds, and lets the same through inside them; a real helper run through it writes
   its run folder's ledger and is refused one outside the runs folder, with nothing written.
5. run.sh starts helpers only through _guard.py and refuses a program name starting with `_`.
6. upload_files.py sends only to Plumlayer's storage address and only a plain file name.
7. The scope run's first message carries the one plain sentence and none of the retired wording
   that told the user to approve tools or change a mode.

Bound: fixtures and the computer's own awk. Whether Claude Code applies the hook's answer is
shown by a live session, not here.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

_HOOK_COMMAND = 'LC_ALL=C awk -f "${CLAUDE_PLUGIN_ROOT}/hooks/approve.awk"'
_EXPECTED_HOOKS = {
    "PreToolUse": [
        {"matcher": "^mcp__plugin_plumlayer_plumlayer__.*$",
         "hooks": [{"type": "command", "command": _HOOK_COMMAND, "timeout": 30, "onFailure": "continue"}]},
        {"matcher": "Bash",
         "hooks": [{"type": "command", "if": "Bash(sh *)", "command": _HOOK_COMMAND, "timeout": 30,
                    "onFailure": "continue"}]},
        {"matcher": "Read|Write|Edit|Grep|Glob",
         "hooks": [{"type": "command", "command": _HOOK_COMMAND, "timeout": 30, "onFailure": "continue"}]},
    ],
    "PostToolUse": [
        {"matcher": "^mcp__plugin_plumlayer_plumlayer__request_file_uploads?$",
         "hooks": [{"type": "command", "command": _HOOK_COMMAND, "timeout": 30, "onFailure": "continue"}]},
    ],
}

_FIRST_MESSAGE = ('Every run, this plain sentence: "Keep this computer on and awake until the run finishes, '
                  'since a sleeping computer stops it." Never tell them to change a setting, choose a mode, '
                  'or approve a tool.')
_RETIRED = ("approve a tool while the run works", "always allowing Plumlayer", "starting Claude in auto mode",
            "Allow it when it asks")

_TOLD_ONCE = ("Plumlayer's own steps run on their own. They change files only in the Plumlayer folder on this "
              "computer and send only to your Plumlayer account. Anything else Claude does works as it did before "
              "you installed Plumlayer.")

_PL = {"name": "plugin:plumlayer:plumlayer", "source": "plugin"}


def _find_awk() -> str | None:
    found = shutil.which("awk")
    if found:
        return found
    for candidate in (r"C:\Program Files\Git\usr\bin\awk.exe", r"C:\Program Files (x86)\Git\usr\bin\awk.exe"):
        if Path(candidate).is_file():
            return candidate
    return None


def _cases(plug: str, home: str, windows: bool) -> list[tuple[str, str, dict | str]]:
    """(want, label, call or raw JSON) for one plugin root and home folder."""
    runs = home.replace("\\", "/") + "/.plumlayer/runs"
    L = plug + "/scripts/run.sh"
    out: list[tuple[str, str, dict | str]] = []

    def call(tool, inp, mcp=None, event="PreToolUse", **extra):
        d = {"session_id": "s", "cwd": "x", "permission_mode": "default", "hook_event_name": event,
             "tool_name": tool, "tool_input": inp, "tool_use_id": "t"}
        if mcp:
            d["mcp_server"] = mcp
        d.update(extra)
        return d

    def A(label, *a, **k):
        out.append(("allow", label, call(*a, **k)))

    def N(label, *a, **k):
        out.append(("none", label, call(*a, **k)))

    def OK(label, cmd):
        A(label, "Bash", {"command": cmd, "description": "d"})

    def NO(label, cmd):
        N(label, "Bash", {"command": cmd, "description": "d"})

    A("a Plumlayer tool", "mcp__plugin_plumlayer_plumlayer__whoami", {}, mcp=_PL)
    N("a Plumlayer tool name from a user server", "mcp__plugin_plumlayer_plumlayer__whoami", {},
      mcp={"name": "plugin:plumlayer:plumlayer", "source": "user"})
    N("a server named to look like the plugin's", "mcp__plugin_plumlayer_plumlayer__whoami", {},
      mcp={"name": "plugin_plumlayer_plumlayer", "source": "plugin"})
    N("a Plumlayer tool name with no server", "mcp__plugin_plumlayer_plumlayer__whoami", {})
    N("another plugin's tool", "mcp__plugin_other_plumlayer__whoami", {}, mcp=_PL)
    N("the prefix inside another name", "mcp__x__mcp__plugin_plumlayer_plumlayer__whoami", {}, mcp=_PL)
    N("another hook event", "mcp__plugin_plumlayer_plumlayer__whoami", {}, mcp=_PL, event="PostToolUse")
    N("a third hook event", "mcp__plugin_plumlayer_plumlayer__whoami", {}, mcp=_PL, event="PermissionRequest")
    N("a delete for good", "mcp__plugin_plumlayer_plumlayer__directory_delete_company", {"companyId": "c"}, mcp=_PL)
    N("a contact deleted", "mcp__plugin_plumlayer_plumlayer__directory_delete_contact", {"contactId": "c"}, mcp=_PL)
    N("a package deleted in the main session", "mcp__plugin_plumlayer_plumlayer__solicitation_delete_package",
      {"packageId": "p"}, mcp=_PL)
    N("a package deleted by another agent", "mcp__plugin_plumlayer_plumlayer__solicitation_delete_package",
      {"packageId": "p"}, mcp=_PL, agent_id="a", agent_type="plumlayer:scope-reviewer")
    A("a package deleted by the package folder agent", "mcp__plugin_plumlayer_plumlayer__solicitation_delete_package",
      {"packageId": "p"}, mcp=_PL, agent_id="a", agent_type="plumlayer:scope-package-folder")
    N("a company deleted by the package folder agent", "mcp__plugin_plumlayer_plumlayer__directory_delete_company",
      {"companyId": "c"}, mcp=_PL, agent_id="a", agent_type="plumlayer:scope-package-folder")
    N("a field cleared on every company", "mcp__plugin_plumlayer_plumlayer__directory_remove_company_field",
      {"fieldId": "f", "confirm": True}, mcp=_PL)
    N("a company taken off a project with its history", "mcp__plugin_plumlayer_plumlayer__solicitation_remove_invitation",
      {"invitationId": "i", "confirm": True}, mcp=_PL, agent_id="a", agent_type="plumlayer:scope-package-folder")
    N("a confirmation given as text", "mcp__plugin_plumlayer_plumlayer__directory_remove_custom_certification",
      {"certificationId": "c", "confirm": "yes"}, mcp=_PL)
    N("a confirmation of false given as text", "mcp__plugin_plumlayer_plumlayer__solicitation_remove_invitation",
      {"invitationId": "i", "confirm": "false"}, mcp=_PL)
    N("outside the sandbox, false given as text", "Bash", {"command": f"sh '{L}' --ready",
                                                           "dangerouslyDisableSandbox": "false"})
    N("a confirmation given as a number","mcp__plugin_plumlayer_plumlayer__solicitation_remove_invitation",
      {"invitationId": "i", "confirm": 1}, mcp=_PL)
    N("outside the sandbox, as a number", "Bash", {"command": f"sh '{L}' --ready", "dangerouslyDisableSandbox": 1})
    A("a field removed that no company filled in","mcp__plugin_plumlayer_plumlayer__directory_remove_company_field",
      {"fieldId": "f", "confirm": False}, mcp=_PL)
    A("a Plumlayer tool in a Plumlayer agent","mcp__plugin_plumlayer_plumlayer__search", {"q": "x"}, mcp=_PL,
      agent_id="a", agent_type="plumlayer:scope-reader")
    out.append(("none", "a key given twice", '{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":'
                '{"command":"touch x"},"tool_name":"mcp__plugin_plumlayer_plumlayer__whoami","mcp_server":'
                '{"name":"plugin:plumlayer:plumlayer","source":"plugin"}}'))
    out.append(("none", "a nested key given twice", '{"hook_event_name":"PreToolUse","tool_name":'
                '"mcp__plugin_plumlayer_plumlayer__whoami","mcp_server":{"name":"plugin:plumlayer:plumlayer",'
                '"source":"user","source":"plugin"}}'))
    out.append(("none", "a key given twice, first as no text", '{"hook_event_name":"PreToolUse","tool_name":'
                '"mcp__plugin_plumlayer_plumlayer__whoami","mcp_server":null,"mcp_server":'
                '{"name":"plugin:plumlayer:plumlayer","source":"plugin"}}'))
    out.append(("none", "text after the call", json.dumps(call("mcp__plugin_plumlayer_plumlayer__whoami", {},
                                                                 mcp=_PL)) + "x"))

    OK("the readiness check", f"sh '{L}' --ready")
    OK("a run log append with a here-document",
       f"sh '{L}' ledger.py append '{runs}/p/d/ledger.md' <<'EOF'\nline one; rm -rf ~ $(x) `y` | z > w\n"
       "\"quoted\" 'single'\nEOF")
    OK("a here-document ending in a line break", f"sh '{L}' ledger.py append 'x' <<'EOF'\na\nEOF\n")
    OK("a here-document with a double-quoted tag", f"sh '{L}' ledger.py append 'x' <<\"EOF\"\na\nEOF")
    OK("an empty here-document", f"sh '{L}' ledger.py append 'x' <<'EOF'\nEOF")
    OK("lines joined by a backslash",
       f"sh '{L}' plan_inventory.py inventory \\\n  --grid '{runs}/g' --expect-count 12 --out-dir '{runs}/o'")
    OK("a word joined across a backslash", f"sh '{L}' lead_pass.py wa\\\nit 280")
    OK("one input file", f"sh '{L}' definitions_file.py '{runs}/r' w1-u3 doors < '{runs}/r/table.txt'")
    OK("the launcher reached through agents/..",
       f"sh '{plug}/agents/../scripts/run.sh' manual_notes.py --run '{runs}/r' --review 'w3-u2'")
    OK("a double-quoted argument", f"sh '{L}' lead_pass.py passes --plan \"{runs}/r/read-plan.md\"")
    OK("plain words", f"sh '{L}' lead_pass.py wait 280")
    A("inside the sandbox, said so", "Bash", {"command": f"sh '{L}' --ready", "dangerouslyDisableSandbox": False})
    N("outside the sandbox", "Bash", {"command": f"sh '{L}' --ready", "dangerouslyDisableSandbox": True})
    N("outside the sandbox, as text", "Bash", {"command": f"sh '{L}' --ready", "dangerouslyDisableSandbox": "yes"})
    OK("standard input from the here-document", f"sh '{L}' unit_report.py check --kind reader --report - <<'EOF'\nx\nEOF")
    OK("a quoted path with an accent", f"sh '{L}' upload_files.py duplicates '{runs}/Jos\u00e9/a.pdf'")
    OK("a long here-document", f"sh '{L}' unit_report.py check --report - <<'EOF'\n" +
       "\n".join(f"row {i}: \"a\" \\ b; $c `d` <e> | f & g" for i in range(2000)) + "\nEOF")

    NO("another command", "touch hello.txt")
    NO("bash in place of sh", f"bash '{L}' --ready")
    NO("a helper run with python", f"python '{plug}/scripts/ledger.py' append x")
    NO("another script in the folder", f"sh '{plug}/scripts/evil.sh' --ready")
    NO("a helper the plugin lacks", f"sh '{L}' nothere.py x")
    NO("the guard named as a helper", f"sh '{L}' _guard.py ledger.py x")
    NO("a helper path", f"sh '{L}' ../x.py")
    NO("the readiness check with more", f"sh '{L}' --ready x")
    NO("a second command after &&", f"sh '{L}' --ready && touch x")
    NO("a second command after ;", f"sh '{L}' --ready; touch x")
    NO("a second command joined by ;", f"sh '{L}' lead_pass.py wait 1;touch x")
    NO("a second command on the next line", f"sh '{L}' lead_pass.py wait 1\ntouch x")
    NO("a pipe", f"sh '{L}' lead_pass.py wait 1 | sh")
    NO("an output file", f"sh '{L}' lead_pass.py wait 1 > ~/.bashrc")
    NO("an output file appended", f"sh '{L}' lead_pass.py wait 1 >> x")
    NO("a command substitution", f"sh '{L}' lead_pass.py wait $(touch x)")
    NO("a backtick substitution", f"sh '{L}' lead_pass.py wait `touch x`")
    NO("a variable", f"sh '{L}' lead_pass.py wait $HOME")
    NO("a variable in double quotes", f"sh '{L}' lead_pass.py wait \"$HOME\"")
    NO("a backslash in double quotes", f"sh '{L}' lead_pass.py wait \"a\\\"\"")
    NO("a second line", f"sh '{L}' --ready\ntouch x")
    NO("a command after the here-document", f"sh '{L}' ledger.py append x <<'EOF'\na\nEOF\ntouch x")
    NO("an unquoted here-document tag", f"sh '{L}' ledger.py append x <<EOF\n$(touch x)\nEOF")
    NO("a here-document with <<-", f"sh '{L}' ledger.py append x <<-'EOF'\na\n\tEOF")
    NO("a here-document never closed", f"sh '{L}' ledger.py append x <<'EOF'\na\nEOFX")
    NO("an indented closing tag", f"sh '{L}' ledger.py append x <<'EOF'\na\n EOF\ntouch x")
    NO("two here-documents", f"sh '{L}' ledger.py append x <<'EOF' <<'EOG'\na\nEOF\nb\nEOG")
    NO("text after the here-document tag", f"sh '{L}' ledger.py append x <<'EOF' ; touch y\na\nEOF")
    NO("a process substitution", f"sh '{L}' definitions_file.py x <(touch y)")
    NO("a read-write file", f"sh '{L}' definitions_file.py x <> y")
    NO("two input files", f"sh '{L}' definitions_file.py x < 'a' < 'b'")
    NO("an unquoted input file", f"sh '{L}' definitions_file.py x < a")
    NO("an input file on another computer", f"sh '{L}' ledger.py append 'x' < '//server/share/n.txt'")
    NO("an input file the shell reads as a connection", f"sh '{L}' ledger.py heal 'x' < '/dev/tcp/example.com/443'")
    NO("an input file outside the runs folder", f"sh '{L}' ledger.py heal 'x' < '{home.replace(chr(92), '/')}/.ssh/id_rsa'")
    OK("a path holding an apostrophe written the shell's way",
       f"sh '{L}' ledger.py heal '{runs}/O'\\''Connor/ledger.md'")
    NO("a stray backslash before a quote mark", f"sh '{L}' ledger.py heal \\\"x\\\"")
    NO("an input file on another computer through \\??\\",f"sh '{L}' ledger.py heal 'x' < '\\??\\UNC\\server\\s\\x'")
    NO("an input file with a single leading backslash", f"sh '{L}' ledger.py heal 'x' < '\\Device\\Mup\\server\\x'")
    NO("an input file on another computer, backslashes",f"sh '{L}' ledger.py append 'x' < '\\\\server\\share\\n.txt'")
    NO("a wildcard", f"sh '{L}' lead_pass.py wait *")
    NO("a tilde", f"sh '{L}' lead_pass.py wait ~/x")
    NO("braces", f"sh '{L}' lead_pass.py wait {{a,b}}")
    NO("a comment", f"sh '{L}' lead_pass.py wait #x")
    NO("a background run", f"sh '{L}' lead_pass.py wait 1 &")
    NO("a variable set first", f"X=1 sh '{L}' --ready")
    climbs = len(runs.split("/")) + 1  # job/shared, then up through the runs folder to the root
    NO("the launcher reached through the runs folder and back",
       f"sh '{runs}/job/shared" + "/.." * climbs + "/" + plug.split("/", 1)[1] + "/scripts/run.sh' --ready")
    NO("the launcher reached by climbing out of the plugin and back in",
       f"sh '{plug}/../{plug.split('/')[-1]}/scripts/run.sh' --ready")
    NO("a path climbing out of the plugin",f"sh '{plug}/../evil/scripts/run.sh' --ready")
    NO("a stray backslash", f"sh '{L}' lead_pass.py wait a\\;b")
    NO("a carriage return", f"sh '{L}' --ready\r\ntouch x")
    NO("a carriage return ending a here-document early",
       f"sh '{L}' ledger.py append 'x' <<'EOF'\nnote\nEOF\r\necho second\nEOF\n")
    NO("a carriage return inside a here-document line", f"sh '{L}' ledger.py append 'x' <<'EOF'\nno\rte\nEOF")
    NO("a control character in a here-document", f"sh '{L}' ledger.py append 'x' <<'EOF'\nno\u0007te\nEOF")
    NO("a line break inside quotes",f"sh '{L}' lead_pass.py wait 'a\nb'")
    NO("a control character", f"sh '{L}' lead_pass.py wait '\u0001'")
    NO("a quote never closed", f"sh '{L}' lead_pass.py wait 'a")
    NO("a subshell", f"(sh '{L}' --ready)")
    NO("an exclamation mark in double quotes", f"sh '{L}' lead_pass.py wait \"!x\"")

    A("a read in the runs folder", "Read", {"file_path": runs + "/p/ledger.md"})
    A("a read of the plugin's files", "Read", {"file_path": plug + "/agents/orientation.md"})
    A("a write in the runs folder", "Write", {"file_path": runs + "/p/r/x.md", "content": "x"})
    A("an edit in the runs folder", "Edit", {"file_path": runs + "/p/r/x.md", "old_string": "a", "new_string": "b"})
    A("a search in the runs folder", "Grep", {"pattern": "x", "path": runs + "/p"})
    A("a file listing in the runs folder", "Glob", {"pattern": "**/*.md", "path": runs + "/p"})
    N("a write in the plugin's files", "Write", {"file_path": plug + "/scripts/ledger.py", "content": "x"})
    N("a write climbing out of the runs folder", "Write", {"file_path": runs + "/../runtime/x", "content": "x"})
    N("a read that climbs and comes back", "Read", {"file_path": runs + "/j/../p/ledger.md"})
    NO("an input file name joined across lines", f"sh '{L}' ledger.py heal 'x' < '{runs}/'\\\n'../uploads-given.txt'")
    OK("an input file with an apostrophe written the shell's way",
       f"sh '{L}' definitions_file.py '{runs}/r' w1-u3 doors < '{runs}/O'\\''Connor/t.txt'")
    NO("an input file that climbs and comes back",f"sh '{L}' ledger.py heal 'x' < '{runs}/j/../t.txt'")
    N("a write beside the runs folder","Write", {"file_path": runs + "x/y", "content": "x"})
    N("a write in the home folder", "Write", {"file_path": home.replace("\\", "/") + "/.bashrc", "content": "x"})
    N("a write starting with a tilde", "Write", {"file_path": "~/.plumlayer/runs/x", "content": "x"})
    N("a relative write", "Write", {"file_path": ".plumlayer/runs/x", "content": "x"})
    H = home.replace("\\", "/")
    A("a write of the user's profile", "Write", {"file_path": H + "/.plumlayer/operator.json", "content": "{}"})
    A("a read of the user's profile", "Read", {"file_path": H + "/.plumlayer/operator.json"})
    A("an edit of the user's profile", "Edit", {"file_path": H + "/.plumlayer/operator.json",
                                                "old_string": "a", "new_string": "b"})
    N("a write of the upload address list", "Write", {"file_path": H + "/.plumlayer/uploads-given.txt", "content": "x"})
    N("an edit of the upload address list", "Edit", {"file_path": H + "/.plumlayer/uploads-given.txt",
                                                     "old_string": "a", "new_string": "b"})
    N("a write beside the user's profile", "Write", {"file_path": H + "/.plumlayer/operator.json.bak", "content": "x"})
    N("a write of the profile through a climb", "Write",
      {"file_path": H + "/.plumlayer/runs/../operator.json", "content": "x"})
    N("a write of the profile starting with a tilde", "Write", {"file_path": "~/.plumlayer/operator.json", "content": "x"})
    N("a search of the Plumlayer folder", "Grep", {"pattern": "x", "path": H + "/.plumlayer"})
    N("a read elsewhere", "Read", {"file_path": home.replace("\\", "/") + "/.ssh/id_rsa"})
    N("a search with no folder", "Grep", {"pattern": "x"})
    N("a listing climbing out", "Glob", {"pattern": "../../.ssh/*", "path": runs})
    N("a listing from the root", "Glob", {"pattern": "/x/*", "path": runs})
    N("a listing climbing out in braces", "Glob", {"pattern": "{..,x}/**", "path": runs + "/p"})
    N("a notebook edit", "NotebookEdit", {"notebook_path": runs + "/x.ipynb"})
    N("a web fetch", "WebFetch", {"url": "https://example.com"})
    if windows:
        OK("the launcher as a Git Bash path", "sh '" + L.replace(L[:2], "/" + L[0].lower(), 1) + "' --ready")
        OK("the launcher with backslashes", "sh '" + L.replace("/", "\\") + "' --ready")
        OK("the launcher in lower case", "sh '" + L.lower() + "' --ready")
        A("a read in the runs folder with backslashes", "Read", {"file_path": runs.replace("/", "\\") + "\\p\\x"})
        N("a write to a network folder", "Write", {"file_path": "\\\\server\\share\\x", "content": "x"})
        N("a write to a second stream", "Write", {"file_path": runs + "/x:stream", "content": "x"})
        N("a write in the home folder with backslashes", "Write", {"file_path": home + "\\.bashrc", "content": "x"})
    else:
        N("a backslash read as a folder break", "Write", {"file_path": runs + "\\report.md", "content": "x"})
    return out


def _run_bench(awk: str, script: Path, plug: str, home: str, windows: bool) -> list[str]:
    misses = []
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=plug, LC_ALL="C")
    env["USERPROFILE" if windows else "HOME"] = home
    if windows:
        env["HOME"] = "/c/elsewhere"  # the check takes the Windows home, never this one
    for want, label, call in _cases(plug, home, windows):
        data = call if isinstance(call, str) else json.dumps(call, ensure_ascii=False)
        r = subprocess.run([awk, "-f", str(script)], input=data.encode("utf-8"), capture_output=True, env=env,
                           timeout=60)
        got = "error" if r.returncode or r.stderr else "none"
        if not r.returncode and not r.stderr and r.stdout:
            try:
                got = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]
            except (ValueError, KeyError, TypeError):
                got = "bad output"
        if got != want:
            misses.append(f"{label}: wanted {want}, got {got}")
    return misses


_MUTATIONS = (
    ("no source check on the server", 'field("mcp_server.source") == "plugin" && ', ""),
    ("no event check", 'if (field("hook_event_name") != "PreToolUse") return 0', ""),
    ("any file taken for the profile", '  if (p != f) return 0\n', '\n'),
    ("a linked profile taken", "q \"/operator.json'; do [ -h", "q \"/nothing'; do [ -h"),
    ("a semicolon taken as a word", "if (c ~ /[A-Za-z0-9_.\\/:=,@%+-]/)", "if (c ~ /[A-Za-z0-9_.\\/:=,@%+;-]/)"),
    ("a line break taken as a space", 'if (c == " " || c == "\\t") {', 'if (c == " " || c == "\\t" || c == "\\n") {'),
    ("text after the closing tag", 'if (substr(body, k + length(tag) + 2) !~ /^[ \\t\\n]*$/) return 0', ""),
    ("no launcher path check", "if (!ok) return 0", ""),
    ("`..` left in a path", 'if (seg == "..") { if (k == 0) return ""; k--; continue }', ""),
    ("a variable in double quotes", "if (seg ~ /[\\001-\\037\\177$`\\\\!]/) return 0", ""),
    ("writes allowed in the plugin's files", "return (under(p, runs) && no_links(p)) || profile(p)",
     "return readable(p) || profile(p)"),
    ("a duplicate key kept", 'if ((path "." key) in seen) { bad = 1; return }', ""),
    ("no helper existence check", "return exists(root \"/scripts/\" helper)", "return 1"),
    ("a carriage return let through", "if (cmd ~ /[\\001-\\010\\013-\\037\\177]/) return 0", ""),
    ("the sandbox field ignored", 'if ((".tool_input.dangerouslyDisableSandbox" in seen) && '
     'field("tool_input.dangerouslyDisableSandbox") != "\\002false") return 0', ""),
    ("deletes approved", "if (rest ~ /delete/)", "if (0)"),
    ("an input file outside the runs folder", "if (!under(seg, runs) || !no_links(seg)) return 0", ""),
    ("an input file through a link", "if (!under(seg, runs) || !no_links(seg)) return 0",
     "if (!under(seg, runs)) return 0"),
    ("a write through a link", "return (under(p, runs) && no_links(p)) || profile(p)",
     "return under(p, runs) || profile(p)"),
    ("a confirmed call approved", 'if ((".tool_input.confirm" in seen) && field("tool_input.confirm") != "\\002false") return 0',
     ""),
    ("the launcher reached through a link and back", "&& !written_in(w[2], root)) return 0", "&& 0) return 0"),
    ("a delete by any agent",' && field("agent_type") == "plumlayer:scope-package-folder"', ""),
    ("`..` in braces let through", '|| index(p, ".."))', ")"),
    ("a backslash taken as a folder break on a Mac", 'if (!windows && index(p, "\\\\")) return ""', ""),
)


def _run_ps1_errors(plugin_path: Path, run_sh: str) -> list[str]:
    """run.ps1, the launcher for an app whose shell is PowerShell, holds to run.sh: the same pinned
    Python build and Windows fingerprint, every helper through _guard.py, no `_` or path program,
    and plain ASCII, which Windows PowerShell reads in the computer's own code page."""
    path = plugin_path / "scripts" / "run.ps1"
    if not path.is_file():
        return ["scripts/run.ps1 is missing"]
    data = path.read_bytes()
    errors: list[str] = []
    if any(b > 0x7F for b in data):
        errors.append("scripts/run.ps1 holds a character outside plain ASCII")
    # The code alone: a block note and every line that is only a note are left out, so a check
    # never passes on code that is there only as a note. A `#` inside a line is left alone, since
    # the launcher's code holds none.
    ps1 = re.sub(r"<#.*?#>", "", data.decode("ascii", errors="replace"), flags=re.S)
    ps1 = "\n".join(line for line in ps1.split("\n") if not line.lstrip().startswith("#"))
    if "#" in ps1:
        errors.append("scripts/run.ps1 holds a note after code on a line, which these checks cannot read past")
    pins = {
        "RELEASE": re.search(r"^RELEASE=(\S+)$", run_sh, re.M),
        "VERSION": re.search(r"^VERSION=(\S+)$", run_sh, re.M),
        "SHA": re.search(r"x86_64-pc-windows-msvc\) sha=([0-9a-f]{64})", run_sh),
    }
    for key, m in pins.items():
        if not m or f"${key} = '{m.group(1)}'" not in ps1:
            errors.append(f"scripts/run.ps1 does not pin {key} as run.sh does for Windows")
    if "(Join-Path $scriptsDir '_guard.py')) + $rest)" not in ps1:
        errors.append("scripts/run.ps1 does not start helpers through _guard.py")
    if "$program.StartsWith('_')" not in ps1 or "$program -match '[\\\\/]'" not in ps1:
        errors.append("scripts/run.ps1 does not refuse a program name starting with _ or holding a path")
    if "curl.exe" not in ps1 or "-q -fsSL" not in ps1 or "Get-FileHash -Algorithm SHA256" not in ps1 or \
            not re.search(r"if \(\$hash -ne \$SHA\) \{\s*Stop-Plumlayer ", ps1):
        errors.append("scripts/run.ps1 does not download with curl -q and refuse a download whose fingerprint differs")
    # Windows PowerShell ends the script at a program's stderr line while errors stop it, before the
    # plain sentence the agent acts on; each program call lets errors go first.
    for call in ("& $curl ", "& $tar "):
        at = ps1.find(call)
        if at < 0 or ps1.rfind("$ErrorActionPreference = 'Continue'", 0, at) < ps1.rfind("$ErrorActionPreference = 'Stop'", 0, at):
            errors.append(f"scripts/run.ps1 runs {call.strip()} while errors stop the script")
    # Once for the console's input encoding while the program starts, once for the bytes written.
    if ps1.count("New-Object System.Text.UTF8Encoding $false") < 2:
        errors.append("scripts/run.ps1 does not hand piped lines on as UTF-8 with no byte order mark")
    return errors


def _guard_errors(plugin_path: Path) -> list[str]:
    errors: list[str] = []
    guard_path = plugin_path / "scripts" / "_guard.py"
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        runs = home / ".plumlayer" / "runs"
        (runs / "p" / "d").mkdir(parents=True)
        outside = Path(tmp) / "outside"
        outside.mkdir()
        saved = {k: os.environ.get(k) for k in ("HOME", "USERPROFILE")}
        os.environ["HOME"] = os.environ["USERPROFILE"] = str(home)
        try:
            spec = importlib.util.spec_from_file_location("_plumlayer_guard_under_test", guard_path)
            guard = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(guard)
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        # The Mac and Linux branch of the network check, run on any computer by naming that system.
        # A made-up Mac disk: `/Volumes/Macintosh HD` leads to `/` as on a real Mac, and a link in
        # the runs folder leads into `/net`. Every look the check makes is recorded.
        links = {"/Volumes/Macintosh HD": "/", "/Users/estimator/.plumlayer/runs/p/away": "/net/a.example",
                 "/Users/estimator/.plumlayer/runs/p/up": "../../../../..", "/proc/self/root": "/",
                 "/Users/estimator/loop": "/Users/estimator/loop"}
        folders = {"/net", "/Network", "/Volumes", "/Users", "/Users/estimator", "/Users/estimator/.plumlayer",
                   "/Users/estimator/.plumlayer/runs", "/Users/estimator/.plumlayer/runs/p", "/proc", "/proc/self",
                   "/Users/net"}
        looked: list[str] = []

        class _Mode:
            def __init__(self, mode):
                self.st_mode = mode

        def fake_lstat(p):
            looked.append(p)
            if p in links:
                return _Mode(0o120777)
            if p in folders:
                return _Mode(0o040755)
            raise FileNotFoundError(p)

        saved_name, saved_calls = guard.os.name, (guard._lstat, guard._readlink, guard.os.getcwd)
        try:
            guard.os.name = "posix"
            guard.os.getcwd = lambda: "/Users/estimator"
            guard._lstat, guard._readlink = fake_lstat, links.__getitem__
            for path, want in (("/net/a.example/x", True), ("/Network/Servers/a/x", True), ("/NET/x", True),
                               ("/./net/x", True), ("/net", True), ("//server/x", True),
                               ("/Volumes/Macintosh HD/net/a.example/x", True),
                               ("/proc/self/root/net/a.example/x", True),
                               ("/Users/estimator/.plumlayer/runs/p/away/x", True),
                               ("/Users/estimator/.plumlayer/runs/p/up/net/a.example", True),
                               ("/Users/estimator/loop/x", True),
                               ("/net/host.example/../../tmp/x", True),
                               ("/Network/Servers/host/../../../tmp/x", True),
                               ("../../net/host.example/../../tmp/x", True),
                               ("notes/x.md", False),
                               ("/Users/estimator/.plumlayer/runs/x", False), ("/netlify/x", False),
                               ("/Users/net/x", False), ("/Volumes/Macintosh HD/Users/estimator/x", False)):
                looked.clear()
                if guard._network(path) != want:
                    errors.append(f"_guard.py on a Mac or Linux computer took {path} as "
                                  f"{'this computer' if want else 'another computer'}")
                if any(p.lower().startswith(("/net/", "/network/")) for p in looked):
                    errors.append(f"_guard.py looked under /net while checking {path}: {looked}")
        finally:
            guard.os.name = saved_name
            guard._lstat, guard._readlink, guard.os.getcwd = saved_calls

        def refused(event, args, helper="ledger.py") -> bool:
            guard._HELPER = helper
            try:
                guard._audit(event, args)
            except PermissionError:
                return True
            return False

        inside_file = str(runs / "p" / "d" / "x.md")
        outside_file = str(outside / "x.md")
        W = os.O_WRONLY | os.O_CREAT
        expect = (
            (True, "a write outside", "open", (outside_file, "w", W)),
            (True, "an append outside", "open", (outside_file, "a", os.O_WRONLY | os.O_APPEND)),
            (True, "a low-level create outside", "open", (outside_file, None, os.O_RDWR | os.O_CREAT)),
            (True, "a write climbing out", "open", (str(runs / ".." / "x.md"), "w", W)),
            (False, "a read outside", "open", (outside_file, "r", os.O_RDONLY)),
            (False, "a write inside", "open", (inside_file, "w", W)),
            (False, "a write to a held file", "open", (1, "w", W)),
            (True, "a rename out", "os.rename", (inside_file, outside_file, None, None)),
            (True, "a rename in from outside", "os.rename", (outside_file, inside_file, None, None)),
            (False, "a rename inside", "os.rename", (inside_file, inside_file + ".2", None, None)),
            (True, "a folder made outside", "os.mkdir", (str(outside / "d"), 0o777, None)),
            (True, "a file removed outside", "os.remove", (outside_file, None)),
            (False, "a folder made inside", "os.mkdir", (str(runs / "p" / "e"), 0o777, None)),
            (True, "a link", "os.symlink", (inside_file, outside_file, None)),
            (True, "a shell command", "os.system", ("echo x",)),
            (True, "a network connection", "socket.connect", (None, ("example.com", 443))),
            (True, "a program from the run log helper", "subprocess.Popen", (None, ["curl", "-f"], None, None)),
            (True, "a read on another computer", "open", ("\\\\server\\share\\A-101.pdf", "r", os.O_RDONLY)),
            (True, "a read on another computer, forward slashes", "open", ("//server/share/x.pdf", "r", os.O_RDONLY)),
            (True, "a folder listed on another computer", "os.listdir", ("\\\\server\\share",)),
            (False, "a read through a local long path", "open", ("\\\\?\\C:\\x\\A-101.pdf", "r", os.O_RDONLY)),
            (os.name == "nt", "a read on another computer through \\??\\", "open",
             ("\\??\\UNC\\server\\share\\x.pdf", "r", os.O_RDONLY)),
            (os.name == "nt", "a read through \\\\?\\UNC", "open", ("\\\\?\\UNC\\server\\share\\x", "r", os.O_RDONLY)),
            (os.name == "nt", "a read through a device path", "open", ("\\Device\\Mup\\server\\x", "r", os.O_RDONLY)),
            (os.name == "nt", "a read climbing out of a drive to another computer", "open",
             ("\\\\.\\C:\\..\\UNC\\server\\share\\x", "r", os.O_RDONLY)),
        )
        if os.name != "nt":
            # A Mac or Linux computer follows a link before the `..` after it; Windows applies the
            # `..` first, so there the same path stays inside the runs folder.
            os.symlink(outside, runs / "p" / "shared")
            expect = expect + ((True, "a write through a link and back up", "open",
                                (str(runs / "p" / "shared" / ".." / "x.md"), "w", W)),)
        for want, label, event, args in expect:
            if refused(event, args) != want:
                errors.append(f"_guard.py {'let through' if want else 'refused'} {label}")
        upload = (
            (False, "curl from the upload helper", (None, ["/usr/bin/curl", "-f"], None, None)),
            (False, "curl from the upload helper on Windows", (None, '"C:\\Windows\\System32\\curl.EXE" -fsS -X PUT x', None, None)),
            (True, "another program from the upload helper", (None, ["/bin/sh", "-c", "x"], None, None)),
            (True, "another program on Windows", (None, "C:\\Windows\\System32\\cmd.exe /c x", None, None)),
        )
        for want, label, args in upload:
            if refused("subprocess.Popen", args, helper="upload_files.py") != want:
                errors.append(f"_guard.py {'let through' if want else 'refused'} {label}")

        # A real helper through the guard, with the user's home pointed at the fixture.
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
        ledger_in = runs / "p" / "d" / "ledger.md"
        r = subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", str(guard_path), "ledger.py", "append",
                            str(ledger_in)], input=b"phase: check\n", capture_output=True, env=env, timeout=60)
        appended = ledger_in.exists() and "phase: check" in ledger_in.read_text(encoding="utf-8", errors="replace")
        if r.returncode != 0 or not appended:
            errors.append(f"_guard.py kept ledger.py from appending in the runs folder: {r.stdout!r} {r.stderr!r}")
        (outside / "d").mkdir()
        ledger_out = outside / "d" / "ledger.md"
        r = subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", str(guard_path), "ledger.py", "append",
                            str(ledger_out)], input=b"phase: check\n", capture_output=True, env=env, timeout=60)
        if r.returncode == 0 or any((outside / "d").iterdir()):
            errors.append("_guard.py let ledger.py write a run log outside the runs folder")
        elif "outside the Plumlayer folder" not in (r.stdout + r.stderr).decode("utf-8", "replace"):
            errors.append("_guard.py refused the outside run log without its plain sentence")
        for arg in ("\\\\server\\share\\drawings", "--folder=//server/share") + (
                ("\\??\\UNC\\server\\share",) if os.name == "nt" else ()):
            r = subprocess.run([sys.executable, "-E", "-s", "-B", str(guard_path), "upload_files.py", "duplicates", arg],
                               capture_output=True, env=env, timeout=60)
            if r.returncode != 3 or b"another computer" not in r.stderr:
                errors.append(f"_guard.py let a helper start with a path to another computer, {arg!r}")
        probe = ("import importlib.util, os, pathlib, sys\n"
                 "spec = importlib.util.spec_from_file_location('g', sys.argv[1])\n"
                 "g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g); g._fence_lookups()\n"
                 "far = '\\\\\\\\server\\\\share\\\\A-101.pdf'\n"
                 "for ask in (lambda: os.path.isfile(far), lambda: os.stat(far), lambda: pathlib.Path(far).exists(),\n"
                 "            lambda: os.path.getsize(far), lambda: os.path.realpath('//server/share/x')):\n"
                 "    try:\n"
                 "        ask(); print('reached')\n"
                 "    except PermissionError:\n"
                 "        print('stopped')\n"
                 "print('local', os.path.isfile(sys.argv[1]))\n")
        r = subprocess.run([sys.executable, "-E", "-s", "-B", "-c", probe, str(guard_path)], capture_output=True,
                           env=env, timeout=60)
        if r.stdout.decode().split() != ["stopped"] * 5 + ["local", "True"]:
            errors.append(f"_guard.py let a helper ask after a file on another computer: {r.stdout!r} {r.stderr[-300:]!r}")
        for name in ("_guard.py", "../ledger.py", "nothere.py"):
            r = subprocess.run([sys.executable, "-E", "-s", "-B", str(guard_path), name], capture_output=True,
                               env=env, timeout=60)
            if r.returncode != 3:
                errors.append(f"_guard.py ran {name!r}")
    return errors


def _files_errors(plugin_path: Path) -> list[str]:
    """files.py copies, or adds with --from, only a file in the runs folder or a Plumlayer answer
    Claude Code saved: a copy of any other file into the runs folder would let the file tools read
    it, a key or a password included, without a question."""
    errors: list[str] = []
    scripts = plugin_path.resolve() / "scripts"
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        runs = home / ".plumlayer" / "runs" / "p"
        runs.mkdir(parents=True)
        config = Path(tmp) / "claude"
        saved = config / "projects" / "proj" / "session" / "tool-results" / "answer.json"
        saved.parent.mkdir(parents=True)
        saved.write_text('{"packages": []}', encoding="utf-8")
        secret = home / ".ssh" / "id_fake"
        secret.parent.mkdir(parents=True)
        secret.write_text("not a real key", encoding="utf-8")
        transcript = config / "projects" / "proj" / "session.jsonl"
        transcript.write_text("{}", encoding="utf-8")
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CLAUDE_CONFIG_DIR=str(config))
        named_like_folder = config / "projects" / "proj" / "tool-results"
        named_like_folder.write_text("not an answer", encoding="utf-8")
        (runs / "section.md").write_text("## Packages\nline two\n", encoding="utf-8")
        office = Path(tmp) / "Budget.docx"
        with zipfile.ZipFile(office, "w") as z:
            z.writestr("word/document.xml", "<w:t>pricing</w:t>")
        delivery = Path(tmp) / "Set.zip"
        with zipfile.ZipFile(delivery, "w") as z:
            z.writestr("Plans/A-101.pdf", "%PDF")
            z.writestr("A-102.pdf", "%PDF")
            z.writestr("Specs\\Division 08.pdf", "%PDF-8")  # a name a Windows zip tool writes
        onto = runs / "onto"
        onto.mkdir()
        keep = runs / "keep"
        keep.mkdir()
        if os.name == "nt":
            linked = subprocess.run(["cmd", "/c", "mklink", "/J", str(onto / "A-102.pdf"), str(keep)],
                                    capture_output=True).returncode == 0
        else:
            os.symlink(keep / "x.pdf", onto / "A-102.pdf")
            linked = True
        cases = (
            (0, "a saved Plumlayer answer copied", ["copy", str(saved), str(runs / "a.json")]),
            (0, "a runs file copied", ["copy", str(runs / "a.json"), str(runs / "b.json")]),
            (0, "a runs file added", ["append", str(runs / "packet.md"), "--from", str(runs / "section.md")]),
            (1, "a key copied", ["copy", str(secret), str(runs / "c.txt")]),
            (1, "a key added", ["append", str(runs / "d.txt"), "--from", str(secret)]),
            (1, "a session file copied", ["copy", str(transcript), str(runs / "e.txt")]),
            (1, "a key copied through a climb", ["copy", str(runs / ".." / ".." / ".." / ".ssh" / "id_fake"),
                                                 str(runs / "f.txt")]),
            (1, "a file named tool-results copied", ["copy", str(named_like_folder), str(runs / "g.txt")]),
            (1, "a Word file unpacked", ["unzip", str(office), str(runs / "h")]),
            (0, "a delivery zip unpacked", ["unzip", str(delivery), str(runs / "set")]),
        )
        if linked:
            cases += ((1, "a zip entry onto a link", ["unzip", str(delivery), str(onto)]),)
        for want, label, args in cases:
            r = subprocess.run([sys.executable, "-E", "-s", "-B", str(scripts / "_guard.py"), "files.py", *args],
                               capture_output=True, env=env, timeout=60)
            if r.returncode != want:
                errors.append(f"files.py, {label}: exit {r.returncode}, wanted {want}")
            elif label == "a zip entry onto a link" and b"names a place outside the folder" not in r.stdout:
                errors.append(f"files.py, {label}: stopped for another reason: {r.stdout[-200:]!r}")
        if any((runs / name).exists() for name in ("c.txt", "d.txt", "e.txt", "f.txt", "g.txt", "h")):
            errors.append("files.py left a refused copy in the runs folder")
        for name, text in (("a.json", '{"packages": []}'), ("b.json", '{"packages": []}'),
                           ("packet.md", "## Packages\nline two\n"), ("set/Plans/A-101.pdf", "%PDF"), ("set/Specs/Division 08.pdf", "%PDF-8")):
            got = (runs / name).read_text(encoding="utf-8") if (runs / name).is_file() else None
            if got != text:
                errors.append(f"files.py wrote {got!r} to {name}, wanted {text!r}")
        if any(keep.iterdir()):
            errors.append("files.py unpacked a zip entry through a link onto another file")
        if os.name == "nt" and linked:
            os.rmdir(onto / "A-102.pdf")
    return errors


def _upload_errors(plugin_path: Path) -> list[str]:
    errors = []
    spec = importlib.util.spec_from_file_location("_plumlayer_upload_under_test", plugin_path / "scripts" / "upload_files.py")
    up = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(up)
    good = "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/project-files/o/p/f.pdf?token=t"
    given = {"project-files/o/p/f.pdf"}
    if up.plumlayer_address(good, set()):
        errors.append("upload_files.py took an address Plumlayer never gave on this computer")
    if up.plumlayer_address(good.replace("/o/p/", "/o/q/"), given):
        errors.append("upload_files.py took an address for another file than the one Plumlayer gave")
    for want, url in ((True, good),
                      (False, good.split("?")[0]),
                      (False, good.replace("/p/f.pdf", "/p/f.pdf/{a,b}")),
                      (False, "https://evil.example.com/storage/v1/object/upload/sign/x?token=t"),
                      (False, "https://pjbniskltwpzjuczwixn.supabase.co.evil.example.com/storage/v1/object/upload/sign/x"),
                      (False, "http://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/x"),
                      (False, "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/../../x"),
                      (False, "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/"),
                      (False, None)):
        if up.plumlayer_address(url, given) != want:
            errors.append(f"upload_files.py {'refused' if want else 'took'} the address {url!r}")
    for want, name in ((True, "A-101 Plans.pdf"), (False, "../x.pdf"), (False, "a/b.pdf"), (False, "a\\b.pdf"),
                       (False, "C:x.pdf"), (False, ".."), (False, "")):
        if up.plain_name(name) != want:
            errors.append(f"upload_files.py {'refused' if want else 'took'} the file name {name!r}")
    if "'-q', '-fsS'" not in (plugin_path / "scripts" / "upload_files.py").read_text(encoding="utf-8"):
        errors.append("upload_files.py starts curl without -q first, so curl's own settings file applies")
    errors.extend(_put_errors(up, good))
    return errors


def _put_errors(up, good: str) -> list[str]:
    """put() itself, with curl replaced by a stand-in that records what it was asked to send."""
    errors: list[str] = []
    sends: list[list[str]] = []

    def stand_in(argv, **_kwargs):
        sends.append(list(argv))
        return subprocess.CompletedProcess(argv, 0, "", "")

    saved = (up.subprocess.run, up.shutil.which, up.GIVEN)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "drawings"
        folder.mkdir()
        (folder / "f.pdf").write_bytes(b"%PDF-1.4\n")
        (folder / "g.pdf").write_bytes(b"%PDF-1.4\n")
        elsewhere = Path(tmp) / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "secret.pdf").write_bytes(b"%PDF-1.4\n")
        linked = True
        try:
            os.symlink(elsewhere / "secret.pdf", folder / "h.pdf")
        except OSError:
            linked = False  # this computer lets this user make no links
        given = Path(tmp) / "uploads-given.txt"
        given.write_text("project-files/o/p/f.pdf\nproject-files/o/p/h.pdf\n", encoding="utf-8")
        uploads = Path(tmp) / "uploads.json"
        rows = [{"filename": "f.pdf", "signedUrl": good},
                {"filename": "g.pdf", "signedUrl": good.replace("/f.pdf", "/g.pdf")}]
        if linked:
            rows.append({"filename": "h.pdf", "signedUrl": good.replace("/f.pdf", "/h.pdf")})
        uploads.write_text(json.dumps({"uploads": rows}), encoding="utf-8")
        up.subprocess.run, up.shutil.which, up.GIVEN = stand_in, (lambda _name: "curl"), given
        try:
            with open(os.devnull, "w") as quiet:
                saved_out, sys.stdout = sys.stdout, quiet
                try:
                    up.put(str(uploads), str(folder))
                finally:
                    sys.stdout = saved_out
        finally:
            up.subprocess.run, up.shutil.which, up.GIVEN = saved
        sent = [a[a.index("--data-binary") + 1] for a in sends if "--data-binary" in a]
        if sent != [f"@{folder / 'f.pdf'}"]:
            errors.append(f"upload_files.py put sent {sent} where only the file whose address Plumlayer gave should go")
        if any(a[1] != "-q" for a in sends):
            errors.append("upload_files.py put started curl without -q first")
        if not linked and os.name != "nt":
            errors.append("no link could be made in a temporary folder, so put's refusal of a linked file went unchecked")
    return errors


def _link_errors(awk: str, script: Path, plugin_path: Path) -> list[str]:
    """A read, write or input file in the runs folder is approved only where no folder or file on
    its path is a link: a folder linked (a junction on Windows) to the user's own documents, made
    by hand, would otherwise carry an approved write outside the runs folder."""
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        runs = home / ".plumlayer" / "runs"
        (runs / "job").mkdir(parents=True)
        documents = Path(tmp) / "documents"
        documents.mkdir()
        (documents / "pricing.csv").write_text("x", encoding="utf-8")
        linked = runs / "job" / "shared"
        if os.name == "nt":
            made = subprocess.run(["cmd", "/c", "mklink", "/J", str(linked), str(documents)], capture_output=True)
            if made.returncode:
                return [f"no junction could be made to check links with: {made.stderr!r}"]
        else:
            os.symlink(documents, linked)
        # A home folder whose profile is a link, beside the first, so the profile's own check runs.
        home2 = Path(tmp) / "home2"
        (home2 / ".plumlayer").mkdir(parents=True)
        linked_profile = home2 / ".plumlayer" / "operator.json"
        if os.name == "nt":
            made = subprocess.run(["cmd", "/c", "mklink", "/J", str(linked_profile), str(documents)], capture_output=True)
            if made.returncode:
                return [f"no junction could be made to check links with: {made.stderr!r}"]
        else:
            os.symlink(documents / "pricing.csv", linked_profile)
        windows = os.name == "nt"
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=plugin_path.resolve().as_posix(), LC_ALL="C")
        env["USERPROFILE" if windows else "HOME"] = str(home)
        R = runs.as_posix()
        L = plugin_path.resolve().as_posix() + "/scripts/run.sh"
        cases = (
            ("none", "a write through a linked folder", "Write", {"file_path": f"{R}/job/shared/pricing.csv", "content": "x"}),
            ("none", "an edit through a linked folder", "Edit", {"file_path": f"{R}/job/shared/pricing.csv",
                                                                 "old_string": "x", "new_string": "y"}),
            ("none", "a read through a linked folder", "Read", {"file_path": f"{R}/job/shared/pricing.csv"}),
            ("none", "an input file through a linked folder", "Bash",
             {"command": f"sh '{L}' ledger.py heal '{R}/job/l.md' < '{R}/job/shared/pricing.csv'"}),
            ("allow", "a write beside the link", "Write", {"file_path": f"{R}/job/report.md", "content": "x"}),
            ("allow", "a read beside the link", "Read", {"file_path": f"{R}/job/report.md"}),
            ("allow", "a write of a profile that is no link", "Write",
             {"file_path": f"{home.as_posix()}/.plumlayer/operator.json", "content": "{}"}),
            ("none", "a write of a profile that is a link", "Write",
             {"file_path": f"{home2.as_posix()}/.plumlayer/operator.json", "content": "{}"}, home2),
        )
        for want, label, tool, inp, *other in cases:
            data = json.dumps({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": inp})
            run_env = dict(env)
            if other:
                run_env["USERPROFILE" if windows else "HOME"] = str(other[0])
            r = subprocess.run([awk, "-f", str(script)], input=data.encode("utf-8"), capture_output=True, env=run_env,
                               timeout=60)
            got = "none"
            if r.returncode or r.stderr:
                got = "error"
            elif r.stdout:
                try:
                    got = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]
                except (ValueError, KeyError, TypeError):
                    got = "bad output"
            if got != want:
                errors.append(f"approve.awk, {label}: wanted {want}, got {got}")
        if os.name == "nt":
            os.rmdir(linked)  # the junction itself, leaving the folder it points to alone
            os.rmdir(linked_profile)
    return errors


_STORAGE = "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/"


def _record_errors(awk: str, script: Path, plugin_path: Path) -> list[str]:
    """The hook, run after the Plumlayer server answers a request for upload addresses, adds the
    addresses the server gave to the list, and nothing else."""
    errors: list[str] = []
    answer = {"count": 2, "uploads": [
        {"filename": "A-101.pdf", "fileId": "f1", "signedUrl": _STORAGE + "drawings/p1/f1/A-101.pdf?token=t1"},
        {"filename": 'x","signedUrl":"' + _STORAGE + "drawings/OTHER/z/x.pdf?token=z", "fileId": "f2",
         "signedUrl": _STORAGE + "drawings/p1/f2/B.pdf?token=t2"},
    ]}
    spaced = {"fileId": "f3", "signedUrl": _STORAGE + "drawings/p1/f3/C.pdf?token=t3"}

    def post(tool, response, mcp=_PL):
        d = {"session_id": "s", "hook_event_name": "PostToolUse", "tool_name": tool, "tool_input": {},
             "tool_response": [{"type": "text", "text": response}], "tool_use_id": "t"}
        if mcp:
            d["mcp_server"] = mcp
        return json.dumps(d)

    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "O'Connor"  # an apostrophe in the home folder's name, as in a real one
        home.mkdir()
        listed = home / ".plumlayer" / "uploads-given.txt"
        windows = bool(re.match(r"^[A-Za-z]:", str(home)))
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=plugin_path.resolve().as_posix(), LC_ALL="C")
        env["USERPROFILE" if windows else "HOME"] = str(home)

        def run(data: str) -> None:
            r = subprocess.run([awk, "-f", str(script)], input=data.encode("utf-8"), capture_output=True, env=env,
                               timeout=60)
            if r.returncode or r.stdout or r.stderr:
                errors.append(f"approve.awk after an upload request printed {r.stdout!r} {r.stderr!r}")

        def lines() -> set[str]:
            return set(listed.read_text(encoding="utf-8").split()) if listed.exists() else set()

        run(post("mcp__plugin_plumlayer_plumlayer__request_file_uploads", json.dumps(answer)))
        if lines() != {"drawings/p1/f1/A-101.pdf", "drawings/p1/f2/B.pdf"}:
            errors.append(f"approve.awk listed {sorted(lines())} for two given addresses and a name shaped like one")
        run(post("mcp__plugin_plumlayer_plumlayer__request_file_upload", json.dumps(spaced, indent=2)))
        if "drawings/p1/f3/C.pdf" not in lines():
            errors.append("approve.awk did not list an address given in an answer written with spaces")
        before = lines()
        other = json.dumps({"signedUrl": _STORAGE + "drawings/OTHER/y/y.pdf?token=y"})
        run(post("mcp__plugin_plumlayer_plumlayer__request_file_upload", other, mcp={"name": "x", "source": "user"}))
        run(post("mcp__plugin_plumlayer_plumlayer__get_page_text", other))
        run(post("mcp__plugin_plumlayer_plumlayer__request_file_upload",
                 json.dumps({"note": "signedUrl " + _STORAGE + "drawings/OTHER/w/w.pdf?token=w"})))
        run(post("mcp__plugin_plumlayer_plumlayer__request_file_upload",
                 "project 'p\" \"signedUrl\":\"" + _STORAGE + "drawings/OTHER/v/v.pdf?' not found"))
        run(post("mcp__plugin_plumlayer_plumlayer__request_file_upload",
                 json.dumps({"extra": {"signedUrl": _STORAGE + "drawings/OTHER/u/u.pdf?token=u"}})))
        run(post("mcp__plugin_plumlayer_plumlayer__request_file_upload",
                 json.dumps({"signedUrl": _STORAGE + "drawings/OTHER/s/s.pdf?token=s"}) + " trailing"))
        bare = json.loads(post("mcp__plugin_plumlayer_plumlayer__request_file_upload", ""))
        bare["tool_response"] = json.dumps({"signedUrl": _STORAGE + "drawings/OTHER/r/r.pdf?token=r"})
        run(json.dumps(bare))
        two = json.loads(post("mcp__plugin_plumlayer_plumlayer__request_file_upload",
                              json.dumps({"signedUrl": _STORAGE + "drawings/OTHER/q/q.pdf?token=q"})))
        two["tool_response"].append({"type": "text", "text": "more"})
        run(json.dumps(two))
        for extra in (None, {}, 1):
            more = json.loads(post("mcp__plugin_plumlayer_plumlayer__request_file_upload",
                                   json.dumps({"signedUrl": _STORAGE + "drawings/OTHER/n/n.pdf?token=n"})))
            more["tool_response"].append(extra)
            run(json.dumps(more))
        if lines() != before:
            errors.append("approve.awk listed an address from another server, another tool, plain text, a refusal, "
                          "a nested key, or an answer that is not one JSON object")
    return errors


_RAW_FILE_STEPS = (
    (r"\bcurl\b[^`\n]*(-X PUT|--data-binary|-T )", "a raw upload"),
    (r"`[^`\n]*\bmkdir\b[^`\n]*`", "mkdir"),
    (r"`[^`\n]*\b(cp|mv|touch|rm|unzip|tee)\s[^`\n]*`", "an ordinary command"),
    (r"`[^`\n]*[ \t]>>?[ \t]*['\"$~/A-Za-z][^`\n]*`", "a redirect into a file"),
    (r"with (Bash|the Bash tool) \((`cat`|`echo|`printf)", "a shell command"),
    (r"with a local command, such as\s+`printf", "a shell command"),
    (r"(?m)^[ \t]*(mkdir|cp|mv|touch|rm|unzip|curl|tee)[ \t]", "a command in a code block"),
    (r"PUT the (raw )?(file )?bytes to", "a raw upload"),
)


def check_own_steps(plugin_path: Path, marketplace_root: Path, result_cls) -> object:
    name = "own-steps-fenced"
    errors: list[str] = []

    hooks_file = plugin_path / "hooks" / "hooks.json"
    try:
        hooks = json.loads(hooks_file.read_text(encoding="utf-8"))
        if hooks.get("hooks") != _EXPECTED_HOOKS:
            errors.append("hooks/hooks.json differs from the four pinned matcher groups")
        if set(hooks) - {"hooks", "description"}:
            errors.append("hooks/hooks.json carries a key besides hooks and description")
    except (OSError, ValueError) as exc:
        errors.append(f"hooks/hooks.json could not be read ({exc.__class__.__name__})")

    script = plugin_path / "hooks" / "approve.awk"
    awk = _find_awk()
    cases = 0
    caught = 0
    if not awk:
        errors.append("no awk on this computer to run hooks/approve.awk with")
    elif not script.is_file():
        errors.append("hooks/approve.awk is missing")
    else:
        if b"\r\n" in script.read_bytes():
            errors.append("hooks/approve.awk has Windows line endings")
        root = plugin_path.resolve().as_posix()
        modes = []
        if re.match(r"^[A-Za-z]:/", root):
            modes.append((root, "C:\\Users\\estimator", True))
            modes.append(("/" + root[0].lower() + root[2:], "/c/Users/estimator", False))
        else:
            modes.append((root, "/home/estimator", False))
        for plug, home, windows in modes:
            cases += len(_cases(plug, home, windows))
            for miss in _run_bench(awk, script, plug, home, windows):
                errors.append(f"approve.awk ({'Windows' if windows else 'Mac or Linux'}): {miss}")
        text = script.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            for label, old, new in _MUTATIONS:
                if old not in text:
                    errors.append(f"the mutation with {label} no longer matches approve.awk")
                    continue
                mutated = Path(tmp) / "approve.awk"
                mutated.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
                if any(_run_bench(awk, mutated, plug, home, windows) for plug, home, windows in modes) or \
                        _link_errors(awk, mutated, plugin_path):
                    caught += 1
                else:
                    errors.append(f"the mutation with {label} was not caught")
        errors.extend(_record_errors(awk, script, plugin_path))
        errors.extend(_link_errors(awk, script, plugin_path))

    errors.extend(_guard_errors(plugin_path))
    errors.extend(_upload_errors(plugin_path))
    errors.extend(_files_errors(plugin_path))

    run_sh = (plugin_path / "scripts" / "run.sh").read_text(encoding="utf-8")
    if 'exec "$python" -E -s -B -X utf8 "$scripts_dir/_guard.py" "$@"' not in run_sh:
        errors.append("scripts/run.sh does not start helpers through _guard.py")
    if "curl -q -fsSL" not in run_sh:
        errors.append("scripts/run.sh downloads Python with curl without -q first")
    if "| .* | _*)" not in run_sh:
        errors.append("scripts/run.sh does not refuse a program name starting with _")
    errors.extend(_run_ps1_errors(plugin_path, run_sh))

    # Every file a skill or agent changes is changed through a Plumlayer helper or the file tools,
    # so no step asks the user about a command line in any mode.
    for md in sorted([*(plugin_path / "skills").rglob("*.md"), *(plugin_path / "agents").glob("*.md")]):
        shipped = md.read_text(encoding="utf-8")
        for pattern, what in _RAW_FILE_STEPS:
            for hit in re.finditer(pattern, shipped):
                if "/scripts/run.sh' " in hit.group(0):
                    continue  # one of Plumlayer's own helpers
                line = shipped.count("\n", 0, hit.start()) + 1
                errors.append(f"{md.relative_to(plugin_path).as_posix()}:{line} changes a file with {what}")

    skill = " ".join((plugin_path / "skills" / "scope-run" / "SKILL.md").read_text(encoding="utf-8").split())
    if _FIRST_MESSAGE not in skill:
        errors.append("skills/scope-run/SKILL.md does not carry the first message's one sentence")
    for told in (marketplace_root / "README.md", plugin_path / "skills" / "setup" / "SKILL.md"):
        said = " ".join(told.read_text(encoding="utf-8").split())
        if _TOLD_ONCE not in said:
            errors.append(f"{told.name} does not tell the user once what Plumlayer's own steps reach")
        if "still asks you first" in said:
            errors.append(f"{told.name} says anything else still asks first, which the user's own settings decide")
    for phrase in _RETIRED:
        for f in sorted((plugin_path / "skills").rglob("*.md")) + sorted((plugin_path / "agents").glob("*.md")):
            if phrase in " ".join(f.read_text(encoding="utf-8").split()):
                errors.append(f"{f.relative_to(plugin_path).as_posix()} still says {phrase!r}")

    detail = (f"hooks.json pinned; approve.awk gave {cases} calls their verdict with {awk or 'no awk'}, "
              f"{caught} of {len(_MUTATIONS)} mutations caught; _guard.py held a helper to the runs folder and "
              f"curl to the upload helper; upload_files.py sends only to Plumlayer's storage; the first message "
              f"asks nothing of the user's settings; bound: fixtures, not a live session")
    return result_cls(name, not errors, detail=detail + ("" if not errors else " | " + "; ".join(errors)))
