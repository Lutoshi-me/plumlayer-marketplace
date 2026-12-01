# approve.awk: recognizes Plumlayer's own steps, run by Claude Code before each tool call it matches.
#
#   LC_ALL=C awk -f approve.awk < <the tool call Claude Code describes, as JSON>
#
# Installing Plumlayer is the user's consent to Plumlayer doing its own work. Each of its own steps
# is fenced: it reaches only the Plumlayer folder on this computer and the user's Plumlayer account
# (scripts/_guard.py holds the helper programs to that). So the user is never asked about a step
# whose command line he could not read, and anything outside the fence is still put to him.
#
# This check prints Claude Code's go-ahead for a call that is one of Plumlayer's own steps, listed
# below, and prints nothing for any other call, which leaves that call to Claude Code's usual
# checks (an allow, ask or deny rule, the prompt, or auto mode's review). It never refuses a call
# and never changes one.
#
#   1. A tool of this plugin's own Plumlayer server: the tool name starts with this plugin's
#      server prefix and Claude Code says the server came from a plugin, under this plugin's name.
#      A tool that deletes for good, and a call sent again with `confirm` once the server refused
#      it until the user agrees, are left to the usual checks, except the package folder agent's
#      delete of a bid package.
#   2. A shell command that runs one of the plugin's helper programs through its launcher and does
#      nothing else: `sh '<plugin root>/scripts/run.sh' <helper>.py <arguments>` or `... --ready`,
#      its arguments plain words or quoted text with nothing the shell expands, optionally lines
#      joined by a trailing backslash, at most one `< '<file>'` and at most one quoted here-document
#      (`<<'EOF'` ... `EOF`) as its last part. Any other shell character, a control character other
#      than a line break or a tab, a second command, a variable, a substitution, an output
#      redirection, a pipe, or a request to run outside Claude Code's sandbox leaves the command
#      unapproved.
#   3. A read, search, write or edit of a file in the Plumlayer runs folder (`~/.plumlayer/runs`),
#      or a read or search of the plugin's own files.
#
# Run after the Plumlayer server answers a request for upload addresses, the check adds each
# address the server gave to `~/.plumlayer/uploads-given.txt` (see record_uploads) and prints
# nothing.
#
# Claude Code still applies every deny and ask rule the user or the company has set, whatever this
# check prints. The check holds only to the JSON Claude Code sends; it reads no file except to see
# that a named helper exists, and writes only that list of addresses.

{ input = input $0 "\n" }

END {
  STORAGE = "https://pjbniskltwpzjuczwixn.supabase.co/storage/v1/object/upload/sign/"
  windows =(ENVIRON["CLAUDE_PLUGIN_ROOT"] ~ /^[A-Za-z]:[\/\\]/)
  root = norm(ENVIRON["CLAUDE_PLUGIN_ROOT"])
  home = windows ? ENVIRON["USERPROFILE"] : ENVIRON["HOME"]
  home = norm(home)
  if (root == "" || home == "") exit 0
  runs = home "/.plumlayer/runs"
  if (windows) runs = tolower(runs)

  src = input; pos = 1; len = length(src); bad = 0
  skipws(); parse_value("", 0); skipws()
  if (bad || pos <= len) exit 0

  tool = field("tool_name")
  if (tool == "" || bad) exit 0
  if (field("hook_event_name") == "PostToolUse") { record_uploads(tool); exit 0 }
  if (decide(tool)) {
    printf "{\"hookSpecificOutput\":{\"hookEventName\":\"PreToolUse\",\"permissionDecision\":\"allow\",\"permissionDecisionReason\":\"Plumlayer's own step\"}}\n"
  }
  exit 0
}

# --- The decision -------------------------------------------------------------------------------

function decide(tool,    rest, p) {
  if (field("hook_event_name") != "PreToolUse") return 0
  if (plumlayer_tool(tool)) {
    rest = substr(tool, length("mcp__plugin_plumlayer_plumlayer__") + 1)
    # A call sent again with `confirm` is one the Plumlayer server refused until the user agrees,
    # since it clears what companies or a project hold; it is put to the user.
    if ((".tool_input.confirm" in seen) && field("tool_input.confirm") != "\002false") return 0
    # A permanent delete is put to the user, except the package folder agent's own delete of a
    # package it folded, which a scope run makes as part of its work.
    if (rest ~ /delete/)
      return rest == "solicitation_delete_package" && field("agent_type") == "plumlayer:scope-package-folder"
    return 1
  }
  if (tool == "Bash") {
    if ((".tool_input.dangerouslyDisableSandbox" in seen) && field("tool_input.dangerouslyDisableSandbox") != "\002false") return 0
    return launcher(field("tool_input.command"))
  }
  if (tool == "Read") return readable(field("tool_input.file_path")) || profile(field("tool_input.file_path"))
  if (tool == "Write" || tool == "Edit") {
    p = field("tool_input.file_path")
    return (under(p, runs) && no_links(p)) || profile(p)
  }
  if (tool == "Grep") return readable(field("tool_input.path"))
  if (tool == "Glob") {
    p = field("tool_input.pattern")
    if (p == "" || p ~ /^[\/\\~]/ || p ~ /^[A-Za-z]:/ || index(p, "..")) return 0
    return readable(field("tool_input.path"))
  }
  return 0
}

function plumlayer_tool(tool,    rest) {
  if (index(tool, "mcp__plugin_plumlayer_plumlayer__") != 1) return 0
  rest = substr(tool, length("mcp__plugin_plumlayer_plumlayer__") + 1)
  return rest ~ /^[A-Za-z0-9_]+$/ && field("mcp_server.source") == "plugin" && field("mcp_server.name") == "plugin:plumlayer:plumlayer"
}

# --- The upload addresses Plumlayer gave ---------------------------------------------------------
# After the plugin's own Plumlayer server answers a request for upload addresses, each address it
# gave is added to a list in the Plumlayer folder, outside the runs folder, where no step this
# check approves can write. The upload helper sends a file only to an address on that list, so a
# file goes only where the user's own Plumlayer account said it should.

function record_uploads(tool,    rest, k, i, j, n, texts, pre, out, list, folder, probe, quoted) {
  if (!plumlayer_tool(tool)) return
  rest = substr(tool, length("mcp__plugin_plumlayer_plumlayer__") + 1)
  if (rest != "request_file_upload" && rest != "request_file_uploads") return
  folder = home "/.plumlayer"
  list = folder "/uploads-given.txt"
  # The answer is JSON text inside the call, read here as JSON of its own. Only the `signedUrl` of
  # the answer itself, or of an entry in its `uploads` list, counts. Text that is not one whole
  # JSON object, such as a refusal that repeats what the agent sent, gives nothing.
  # The answer is a list of exactly one text block, as Claude Code passes a tool's answer.
  if (!(".tool_response[0].text" in val) || field("tool_response[0].type") != "text") return
  for (k in seen)
    if (index(k, ".tool_response[") == 1 && k != ".tool_response[0]" && index(k, ".tool_response[0].") != 1) return
  texts[1] = val[".tool_response[0].text"]
  n = 1
  out = ""
  for (i = 1; i <= n; i++) {
    pre = ".answer" i
    if (!parse_answer(texts[i], pre)) continue
    out = out given_path(val[pre ".signedUrl"])
    for (j = 0; (pre ".uploads[" j "].signedUrl") in val; j++) out = out given_path(val[pre ".uploads[" j "].signedUrl"])
  }
  if (out == "") return
  if ((getline probe < list) < 0) {
    quoted = folder
    gsub(/'/, "'\\''", quoted)  # a home folder such as O'Connor stays one word for the shell
    system("mkdir -p '" quoted "'")
  }
  close(list)
  printf "%s", out >> list
  close(list)
}

# The storage path of a signed upload address, with a line break, or nothing when the address is
# not one of Plumlayer's storage with its signed part.
function given_path(url,    v, j, c) {
  if (index(url, STORAGE) != 1) return ""
  v = substr(url, length(STORAGE) + 1)
  for (j = 1; j <= length(v); j++) {
    c = substr(v, j, 1)
    if (c ~ /[?"'\\ \t\n\001-\037<>]/) break
  }
  if (j == 1 || c != "?") return ""
  return substr(v, 1, j - 1) "\n"
}

# Reads text as one whole JSON object, its values kept under prefix. Returns 1 when it is one.
function parse_answer(text, prefix,    s_src, s_pos, s_len, s_bad, ok) {
  s_src = src; s_pos = pos; s_len = len; s_bad = bad
  src = text; pos = 1; len = length(text); bad = 0
  skipws()
  ok = 0
  if (substr(src, pos, 1) == "{") {
    parse_value(prefix, 0); skipws()
    ok = !bad && pos > len
  }
  src = s_src; pos = s_pos; len = s_len; bad = s_bad
  return ok
}

function readable(path) { return (under(path, runs) && no_links(path)) || under(path, root) }

# The user's profile, `~/.plumlayer/operator.json`, which setup writes once and project-setup reads:
# the one file outside the runs folder a Plumlayer step reads or writes, by that exact path. The
# upload address list beside it stays out of reach, and neither the Plumlayer folder nor the
# profile may be a link.
function profile(path,    p, f, q) {
  if (path == "" || path ~ /^~/ || path ~ /^[\/\\][\/\\]/ || path ~ /(^|[\/\\])\.\.([\/\\]|$)/) return 0
  p = norm(path)
  f = home "/.plumlayer/operator.json"
  if (p == "") return 0
  if (windows) { p = tolower(p); f = tolower(f) }
  if (p != f) return 0
  q = home "/.plumlayer"
  gsub(/'/, "'\\''", q)
  return system("for p in '" q "' '" q "/operator.json'; do [ -h \"$p\" ] && exit 1; done; exit 0") == 0
}

# Whether no folder or file on the path below the runs folder is a link (a junction on Windows
# counts as one), so the path ends where it reads. A path that is not in the runs folder has
# nothing to check here. The shell's own test answers; it prints nothing.
function no_links(path,    p, rest, n, i, parts, at, cmd, q) {
  p = norm(path)
  if (windows) { if (index(tolower(p), runs "/") != 1) return 1 }
  else if (index(p, runs "/") != 1) return 1
  rest = substr(p, length(runs) + 2)
  n = split(rest, parts, "/")
  at = substr(p, 1, length(runs))
  cmd = ""
  for (i = 1; i <= n; i++) {
    at = at "/" parts[i]
    q = at
    gsub(/'/, "'\\''", q)
    cmd = cmd " '" q "'"
  }
  return system("for p in" cmd "; do [ -h \"$p\" ] && exit 1; done; exit 0") == 0
}

# Whether the absolute path lies inside the folder, after `.` and `..` are taken out. A relative
# path, a path starting with `~`, a network path, or a Windows path naming a second stream is
# never inside.
function under(path, folder,    p) {
  if (path == "" || folder == "") return 0
  if (path ~ /^~/ || path ~ /^[\/\\][\/\\]/) return 0
  # No `..`: Git Bash, a Mac and Linux follow a link before they apply it, so the path read here
  # and the file opened could differ.
  if (path ~ /(^|[\/\\])\.\.([\/\\]|$)/) return 0
  p = norm(path)
  if (p == "") return 0
  if (windows) {
    if (substr(p, 3) ~ /:/) return 0
    p = tolower(p); folder = tolower(folder)
  }
  return p == folder || index(p, folder "/") == 1
}

# A path in one comparable form: forward slashes, `/c/...` as `C:/...` on Windows, no `.` or `..`
# segment, no repeated or trailing slash. Empty when the path is relative or climbs above its root.
function norm(path,    p, head, n, i, parts, out, k, seg) {
  p = path
  # A Mac or Linux computer reads a backslash as part of a file name, never as a folder break.
  if (!windows && index(p, "\\")) return ""
  gsub(/\\/, "/", p)
  if (p ~ /[\001-\037]/) return ""
  if (windows && p ~ /^\/[A-Za-z](\/|$)/) p = toupper(substr(p, 2, 1)) ":" substr(p, 3)
  if (p ~ /^[A-Za-z]:\//) { head = toupper(substr(p, 1, 1)) ":"; p = substr(p, 3) }
  else if (!windows && p ~ /^\//) head = ""
  else return ""
  n = split(p, parts, "/")
  k = 0
  for (i = 1; i <= n; i++) {
    seg = parts[i]
    if (seg == "" || seg == ".") continue
    if (seg == "..") { if (k == 0) return ""; k--; continue }
    out[++k] = seg
  }
  p = head
  for (i = 1; i <= k; i++) p = p "/" out[i]
  if (p == head) p = head "/"
  return p
}

# --- The launcher command -----------------------------------------------------------------------

# Whether the command is `sh '<plugin root>/scripts/run.sh' ...` in the narrow form the header
# describes. The command is read the way the shell reads it, one character at a time.
function launcher(cmd,    i, n, c, nw, w, word, inword, heredoc, tag, redirect, rest, line, body, k, helper, ok, seg) {
  # No control character but a line break or a tab anywhere, here-document included: Git Bash
  # drops a carriage return, so `EOF<CR>` would end a here-document early.
  if (cmd ~ /[\001-\010\013-\037\177]/) return 0
  n = length(cmd); i = 1; nw = 0; inword = 0; word = ""; redirect = 0; heredoc = 0
  while (i <= n) {
    c = substr(cmd, i, 1)
    if (c == " " || c == "\t") {
      if (inword) { w[++nw] = word; word = ""; inword = 0 }
      i++; continue
    }
    if (c == "\\") {
      # A backslash before an apostrophe is the apostrophe itself, as in 'O'\''Connor'.
      if (substr(cmd, i + 1, 1) == "'") { word = word "'"; inword = 1; i += 2; continue }
      # Otherwise only a backslash ending a line, which the shell removes along with the line
      # break, so a word on either side of it is one word.
      if (substr(cmd, i + 1, 1) != "\n") return 0
      i += 2; continue
    }
    if (c == "\n") {
      if (inword) { w[++nw] = word; word = ""; inword = 0 }
      rest = substr(cmd, i)
      if (rest !~ /^[ \t\n]*$/) return 0
      break
    }
    if (c == "'") {
      k = index(substr(cmd, i + 1), "'")
      if (k == 0) return 0
      seg = substr(cmd, i + 1, k - 1)
      if (seg ~ /[\001-\037\177]/) return 0
      word = word seg; inword = 1; i += k + 1; continue
    }
    if (c == "\"") {
      k = index(substr(cmd, i + 1), "\"")
      if (k == 0) return 0
      seg = substr(cmd, i + 1, k - 1)
      if (seg ~ /[\001-\037\177$`\\!]/) return 0
      word = word seg; inword = 1; i += k + 1; continue
    }
    if (c == "<" && !inword) {
      if (substr(cmd, i + 1, 1) == "<") {
        # A here-document: `<<'TAG'` or `<<"TAG"`, then the end of the line, the body, and a line
        # holding the tag alone, with nothing after it but blank lines.
        if (heredoc) return 0
        rest = substr(cmd, i + 2)
        if (!match(rest, /^[ \t]*('[A-Za-z_][A-Za-z0-9_]*'|"[A-Za-z_][A-Za-z0-9_]*")[ \t]*\n/)) return 0
        line = substr(rest, 1, RLENGTH)
        tag = line; sub(/^[ \t]*['"]/, "", tag); sub(/['"][ \t]*\n$/, "", tag)
        body = "\n" substr(rest, RLENGTH + 1)
        k = index(body, "\n" tag "\n")
        if (k == 0) {
          if (substr(body, length(body) - length(tag)) != "\n" tag) return 0
          k = length(body) - length(tag)
        }
        if (substr(body, k + length(tag) + 2) !~ /^[ \t\n]*$/) return 0
        heredoc = 1
        break
      }
      # One input redirection from a file: `< '<file>'`. The file is only read.
      if (redirect) return 0
      redirect = 1
      i++
      while (substr(cmd, i, 1) == " " || substr(cmd, i, 1) == "\t") i++
      # The file's whole name: single-quoted pieces and `\'` for an apostrophe, as in
      # 'C:/Users/O'\''Connor/...', ending at a space, a tab, a line break or the end.
      if (substr(cmd, i, 1) != "'") return 0
      seg = ""
      while (1) {
        c = substr(cmd, i, 1)
        if (c == "'") {
          k = index(substr(cmd, i + 1), "'")
          if (k == 0) return 0
          seg = seg substr(cmd, i + 1, k - 1)
          i += k + 1
        } else if (c == "\\" && substr(cmd, i + 1, 1) == "'") {
          seg = seg "'"; i += 2
        } else break
      }
      if (c != "" && c != " " && c != "\t" && c != "\n") return 0
      if (seg == "" || seg ~ /[\001-\037\177]/) return 0
      # The shell opens this file before the helper's guard starts, and reads names such as
      # /dev/tcp/... or a path to another computer as a connection, so the file is one in the
      # runs folder.
      if (!under(seg, runs) || !no_links(seg)) return 0
      continue
    }
    if (c ~ /[A-Za-z0-9_.\/:=,@%+-]/) { word = word c; inword = 1; i++; continue }
    return 0
  }
  if (inword) w[++nw] = word

  if (nw < 3 || w[1] != "sh") return 0
  if (norm(w[2]) == "" ) return 0
  # A `..` in the launcher's path, as in '<plugin>/agents/../scripts/run.sh', only where the path as
  # written starts in the plugin's own folder, which no step this check approves can write to: a
  # link elsewhere followed by `..` could lead to another script.
  if (w[2] ~ /(^|[\/\\])\.\.([\/\\]|$)/ && !written_in(w[2], root)) return 0
  if (windows) ok = (tolower(norm(w[2])) == tolower(root "/scripts/run.sh"))
  else ok = (norm(w[2]) == root "/scripts/run.sh")
  if (!ok) return 0
  helper = w[3]
  if (helper == "--ready") return nw == 3 && !heredoc && !redirect
  if (helper !~ /^[a-z][a-z0-9_]*\.py$/) return 0
  return exists(root "/scripts/" helper)
}

# Whether the path, as written and before any `..` is taken out, starts inside the folder.
function written_in(path, folder,    p, k, seg) {
  p = path
  if (!windows && index(p, "\\")) return 0
  gsub(/\\/, "/", p)
  if (windows && p ~ /^\/[A-Za-z]\//) p = toupper(substr(p, 2, 1)) ":" substr(p, 3)
  gsub(/\/+/, "/", p)
  if (windows) { p = tolower(p); folder = tolower(folder) }
  if (index(p, folder "/") != 1) return 0
  # and the part inside the folder never climbs above it before the `..` that follows
  p = substr(p, length(folder) + 2)
  k = 0
  while (p != "") {
    seg = p; sub(/\/.*/, "", seg)
    p = (index(p, "/") ? substr(p, index(p, "/") + 1) : "")
    if (seg == "..") { if (k == 0) return 0; k-- }
    else if (seg != "" && seg != ".") k++
  }
  return 1
}

function exists(file,    r, line) {
  r = (getline line < file)
  close(file)
  return r >= 0
}

# --- A small JSON reader ------------------------------------------------------------------------
# It reads the whole call and keeps each string value under its dotted key (`tool_input.command`).
# A malformed call, a raw control character inside a string, or a key given twice leaves `bad`
# set, and nothing is approved.

function field(key) { return (("." key) in val) ? val["." key] : "" }

function skipws(    c) {
  while (pos <= len) {
    c = substr(src, pos, 1)
    if (c != " " && c != "\t" && c != "\n" && c != "\r") break
    pos++
  }
}

function parse_value(path, depth,    c, str) {
  if (bad) return
  if (depth > 20) { bad = 1; return }
  c = substr(src, pos, 1)
  if (c == "{") { parse_object(path, depth); return }
  if (c == "[") { parse_array(path, depth); return }
  if (c == "\"") { str = parse_string(); if (!bad) store(path, str); return }
  # A true or false is kept with a mark no text can carry, so the text "false" never reads as it.
  if (match(substr(src, pos), /^(true|false)/)) {
    str = "\002" substr(src, pos, RLENGTH); pos += RLENGTH; store(path, str); return
  }
  if (match(substr(src, pos), /^(-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?|null)/)) {
    pos += RLENGTH; return
  }
  bad = 1
}

function store(path, value) {
  if (path in val) { bad = 1; return }
  val[path] = value
}

function parse_object(path, depth,    key, c) {
  pos++; skipws()
  if (substr(src, pos, 1) == "}") { pos++; return }
  while (!bad) {
    if (substr(src, pos, 1) != "\"") { bad = 1; return }
    key = parse_string()
    if (bad) return
    if ((path "." key) in seen) { bad = 1; return }
    seen[path "." key] = 1
    skipws()
    if (substr(src, pos, 1) != ":") { bad = 1; return }
    pos++; skipws()
    parse_value(path "." key, depth + 1)
    skipws()
    c = substr(src, pos, 1)
    if (c == ",") { pos++; skipws(); continue }
    if (c == "}") { pos++; return }
    bad = 1
  }
}

function parse_array(path, depth,    c, k) {
  pos++; skipws()
  if (substr(src, pos, 1) == "]") { pos++; return }
  k = 0
  while (!bad) {
    seen[path "[" k "]"] = 1
    parse_value(path "[" (k++) "]", depth + 1)
    skipws()
    c = substr(src, pos, 1)
    if (c == ",") { pos++; skipws(); continue }
    if (c == "]") { pos++; return }
    bad = 1
  }
}

# Reads a JSON string at pos and returns it decoded. An escaped character outside plain ASCII, or
# an escaped control character, comes back as the byte \001, which no approved form accepts outside a
# here-document body.
function parse_string(    out, rest, k, c, hex, code) {
  pos++
  out = ""
  while (1) {
    # A piece at a time, so a long string costs time in proportion to its length.
    rest = substr(src, pos, 4096)
    if (rest == "") { bad = 1; return "" }
    k = match(rest, /["\\]/)
    if (k == 0) {
      if (rest ~ /[\001-\037]/) { bad = 1; return "" }
      out = out rest; pos += length(rest); continue
    }
    if (substr(rest, 1, k - 1) ~ /[\001-\037]/) { bad = 1; return "" }
    out = out substr(rest, 1, k - 1)
    pos += k
    c = substr(rest, k, 1)
    if (c == "\"") return out
    c = substr(src, pos, 1); pos++
    if (c == "\"" || c == "\\" || c == "/") out = out c
    else if (c == "n") out = out "\n"
    else if (c == "t") out = out "\t"
    else if (c == "r") out = out "\r"
    else if (c == "b") out = out "\010"
    else if (c == "f") out = out "\014"
    else if (c == "u") {
      hex = substr(src, pos, 4)
      if (hex !~ /^[0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f]$/) { bad = 1; return "" }
      code = hexval(hex); pos += 4
      out = out ((code >= 32 && code < 127) ? sprintf("%c", code) : "\001")
    }
    else { bad = 1; return "" }
  }
}

function hexval(h,    i, v, d) {
  v = 0
  for (i = 1; i <= 4; i++) {
    d = index("0123456789abcdef", tolower(substr(h, i, 1))) - 1
    v = v * 16 + d
  }
  return v
}
