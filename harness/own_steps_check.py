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
    ]
}

_FIRST_MESSAGE = ('Every run, this plain sentence: "Keep this computer on and awake until the run finishes, '
                  'since a sleeping computer stops it." Never tell them to change a setting, choose a mode, '
                  'or approve a tool.')
_RETIRED = ("approve a tool while the run works", "always allowing Plumlayer", "starting Claude in auto mode",
            "Allow it when it asks")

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

    def call(tool, inp, mcp=None, event="PreToolUse"):
        d = {"session_id": "s", "cwd": "x", "permission_mode": "default", "hook_event_name": event,
             "tool_name": tool, "tool_input": inp, "tool_use_id": "t"}
        if mcp:
            d["mcp_server"] = mcp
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
    NO("a wildcard", f"sh '{L}' lead_pass.py wait *")
    NO("a tilde", f"sh '{L}' lead_pass.py wait ~/x")
    NO("braces", f"sh '{L}' lead_pass.py wait {{a,b}}")
    NO("a comment", f"sh '{L}' lead_pass.py wait #x")
    NO("a background run", f"sh '{L}' lead_pass.py wait 1 &")
    NO("a variable set first", f"X=1 sh '{L}' --ready")
    NO("a path climbing out of the plugin", f"sh '{plug}/../evil/scripts/run.sh' --ready")
    NO("a stray backslash", f"sh '{L}' lead_pass.py wait a\\;b")
    NO("a carriage return", f"sh '{L}' --ready\r\ntouch x")
    NO("a line break inside quotes", f"sh '{L}' lead_pass.py wait 'a\nb'")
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
    N("a write beside the runs folder", "Write", {"file_path": runs + "x/y", "content": "x"})
    N("a write in the home folder", "Write", {"file_path": home.replace("\\", "/") + "/.bashrc", "content": "x"})
    N("a write starting with a tilde", "Write", {"file_path": "~/.plumlayer/runs/x", "content": "x"})
    N("a relative write", "Write", {"file_path": ".plumlayer/runs/x", "content": "x"})
    N("a read elsewhere", "Read", {"file_path": home.replace("\\", "/") + "/.ssh/id_rsa"})
    N("a search with no folder", "Grep", {"pattern": "x"})
    N("a listing climbing out", "Glob", {"pattern": "../../.ssh/*", "path": runs})
    N("a listing from the root", "Glob", {"pattern": "/x/*", "path": runs})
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
    ("a semicolon taken as a word", "if (c ~ /[A-Za-z0-9_.\\/:=,@%+-]/)", "if (c ~ /[A-Za-z0-9_.\\/:=,@%+;-]/)"),
    ("a line break taken as a space", 'if (c == " " || c == "\\t") {', 'if (c == " " || c == "\\t" || c == "\\n") {'),
    ("text after the closing tag", 'if (substr(body, k + length(tag) + 2) !~ /^[ \\t\\n]*$/) return 0', ""),
    ("no launcher path check", "if (!ok) return 0", ""),
    ("`..` left in a path", 'if (seg == "..") { if (k == 0) return ""; k--; continue }', ""),
    ("a variable in double quotes", "if (seg ~ /[\\001-\\037\\177$`\\\\!]/) return 0", ""),
    ("writes allowed in the plugin's files", 'return under(field("tool_input.file_path"), runs)',
     'return readable(field("tool_input.file_path"))'),
    ("a duplicate key kept", 'if ((path "." key) in seen) { bad = 1; return }', ""),
    ("no helper existence check", "return exists(root \"/scripts/\" helper)", "return 1"),
)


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
        )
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
        for name in ("_guard.py", "../ledger.py", "nothere.py"):
            r = subprocess.run([sys.executable, "-E", "-s", "-B", str(guard_path), name], capture_output=True,
                               env=env, timeout=60)
            if r.returncode != 3:
                errors.append(f"_guard.py ran {name!r}")
    return errors


def _upload_errors(plugin_path: Path) -> list[str]:
    errors = []
    spec = importlib.util.spec_from_file_location("_plumlayer_upload_under_test", plugin_path / "scripts" / "upload_files.py")
    up = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(up)
    good = "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/project-files/o/p/f.pdf?token=t"
    for want, url in ((True, good),
                      (False, "https://evil.example.com/storage/v1/object/upload/sign/x?token=t"),
                      (False, "https://pjbniskltwpzjuczwixn.supabase.co.evil.example.com/storage/v1/object/upload/sign/x"),
                      (False, "http://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/x"),
                      (False, "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/../../x"),
                      (False, "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/"),
                      (False, None)):
        if up.plumlayer_address(url) != want:
            errors.append(f"upload_files.py {'refused' if want else 'took'} the address {url!r}")
    for want, name in ((True, "A-101 Plans.pdf"), (False, "../x.pdf"), (False, "a/b.pdf"), (False, "a\\b.pdf"),
                       (False, "C:x.pdf"), (False, ".."), (False, "")):
        if up.plain_name(name) != want:
            errors.append(f"upload_files.py {'refused' if want else 'took'} the file name {name!r}")
    return errors


def check_own_steps(plugin_path: Path, marketplace_root: Path, result_cls) -> object:
    name = "own-steps-fenced"
    errors: list[str] = []

    hooks_file = plugin_path / "hooks" / "hooks.json"
    try:
        hooks = json.loads(hooks_file.read_text(encoding="utf-8"))
        if hooks.get("hooks") != _EXPECTED_HOOKS:
            errors.append("hooks/hooks.json differs from the three pinned matcher groups")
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
                if any(_run_bench(awk, mutated, plug, home, windows) for plug, home, windows in modes):
                    caught += 1
                else:
                    errors.append(f"the mutation with {label} was not caught")

    errors.extend(_guard_errors(plugin_path))
    errors.extend(_upload_errors(plugin_path))

    run_sh = (plugin_path / "scripts" / "run.sh").read_text(encoding="utf-8")
    if 'exec "$python" -E -s -B -X utf8 "$scripts_dir/_guard.py" "$@"' not in run_sh:
        errors.append("scripts/run.sh does not start helpers through _guard.py")
    if "| .* | _*)" not in run_sh:
        errors.append("scripts/run.sh does not refuse a program name starting with _")

    skill = " ".join((plugin_path / "skills" / "scope-run" / "SKILL.md").read_text(encoding="utf-8").split())
    if _FIRST_MESSAGE not in skill:
        errors.append("skills/scope-run/SKILL.md does not carry the first message's one sentence")
    for phrase in _RETIRED:
        for f in sorted((plugin_path / "skills").rglob("*.md")) + sorted((plugin_path / "agents").glob("*.md")):
            if phrase in " ".join(f.read_text(encoding="utf-8").split()):
                errors.append(f"{f.relative_to(plugin_path).as_posix()} still says {phrase!r}")

    detail = (f"hooks.json pinned; approve.awk gave {cases} calls their verdict with {awk or 'no awk'}, "
              f"{caught} of {len(_MUTATIONS)} mutations caught; _guard.py held a helper to the runs folder and "
              f"curl to the upload helper; upload_files.py sends only to Plumlayer's storage; the first message "
              f"asks nothing of the user's settings; bound: fixtures, not a live session")
    return result_cls(name, not errors, detail=detail + ("" if not errors else " | " + "; ".join(errors)))
