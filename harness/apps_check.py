"""
apps_check.py: the checks that hold one source to one package per app.

Every skill, agent rule and helper program is written once under `src/`, and `build.py` writes one
package per app from it: Claude Code's at `plugins/plumlayer`, Codex's at `plugins/plumlayer-codex`.
The packages differ only in their configuration and in the fill-ins each app's folder under `apps/`
gives. These checks hold that:

  build-in-sync       every package on disk is what the source builds, byte for byte, and every
                      package carries the same source files; a hand edit to a package fails here
  app-neutral-source  no rule under `src/` names a step only Claude Code can take; those words
                      live in `apps/claude-code/fills/` and reach Claude Code's package alone
  codex-package       the same scan over Codex's built package and its fill files
  codex-helper-models every start of a helper in Codex's package names the model `helper models`
                      in `apps/codex/app.json` gives that helper
  helper-rules-line   every agent file opens its body with `Plumlayer helper rules: <name>.`, and
                      every dispatch template in the source starts its helper through a fill-in and
                      carries a `Rules:` line naming that agent's file and that line, so an app that
                      does not load the plugin's agent files still hands each helper its rules;
                      a block with a `Project:` line is a dispatch and must open with a start fill-in
  default-fills       every fill-in the source uses has a default under `fills/` in plain words any
                      app can follow, naming no app and no app's own tool, except the three every
                      app gives (its name, its version command, its oldest version); every fill
                      file is used; no app repeats a default word for word, so an app's folder
                      holds only what that app does differently

Bound: text only. These prove what the shipped text says, not what a running app does with it.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

# Words only Claude Code's own tools, parameters and behaviour carry. A rule naming one of them is
# a step only Claude Code can follow.
CLAUDE_ONLY_RE = re.compile(
    r"Claude|CLAUDE_|run_in_background|subagent_type|Request interrupted|\bMonitor\b|AskUserQuestion|"
    r"\bheadless\b|tool-results|desktop app|agent id\b|idle minutes|"
    r"\b(?:Bash|Read|Write|Grep|Glob|Edit|Skill|Agent) tool\b|`(?:Read|Write|Bash|Grep|Glob|Edit)`|"
    r"\bAgent call|\$ARGUMENTS|`plumlayer:[a-z]|/mcp\b|mcp__plugin|\bBash\b|\bclaude\s+--|"
    r"`offset` set to|`pages`\s+parameter"
)
# Words only one app's own tools carry, beyond Claude Code's: a default naming one is no default.
APP_TOOL_RE = re.compile(
    r"spawn_agent|wait_agent|fork_turns|apply_patch|request_user_input|exec_command|`rg\b|\bcodex\b|\bclaude\b",
    re.IGNORECASE)
# A fill-in's name, whatever its value holds, a `{value}` passed on included.
TOKEN_NAME_RE = re.compile(r"\{\{([a-z][a-z0-9-]*)")
START_RE = re.compile(r"\{\{start(?::([a-z-]+)|-window-reader|-general)\}\}")
RULES_LINE = "Plumlayer helper rules: {name}."
CODEX_PACKAGE = ("plugins", "plumlayer-codex")


def _build(root: Path):
    spec = importlib.util.spec_from_file_location("plumlayer_build", root / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _md(base: Path) -> list[Path]:
    return sorted(p for p in base.rglob("*.md") if p.is_file())


def _hits(paths: list[Path], root: Path) -> list[str]:
    found = []
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in CLAUDE_ONLY_RE.finditer(line):
                found.append(f"{path.relative_to(root).as_posix()}:{number}: {m.group(0)!r}")
    return found


def build_errors(root: Path) -> list[str]:
    build = _build(root)
    try:
        version = build._version()
        apps = build._apps()
        errors = []
        source_sets = {}
        for app, config in apps:
            errors += build.differences(app, config, version)
            built = build.package(app, config, version)
            source_sets[app] = {rel for rel in built if (build.SOURCE / rel).is_file()}
        if build.MARKETPLACE.read_bytes() != build.marketplace(version):
            errors.append(".claude-plugin/marketplace.json: its versions are not VERSION")
        first = next(iter(source_sets.values()), set())
        for app, files in source_sets.items():
            if files != first:
                errors.append(f"{app}'s package carries other source files than the first app's")
        return errors
    except build.BuildError as e:
        return [f"build stopped: {e}"]


def default_fill_errors(root: Path) -> tuple[list[str], int, dict[str, int]]:
    """What breaks the defaults' rules, the count of defaults, and how many fill files each app keeps."""
    build = _build(root)
    errors = []
    shared = build.defaults()
    apps = {app: build.own_fills(app) for app, _config in build._apps()}
    # Used means reached from the rules: a fill-in the source names, then each one a reached fill's
    # text names, in the defaults or any app's own words. Two fills naming only each other are not.
    in_rows = set()
    frontier = set()
    for path in _md(root / "src"):
        for line in path.read_text(encoding="utf-8").splitlines():
            # The line the build puts copied passages in place of is no fill-in.
            if line.strip() == build.COPY_MARK:
                continue
            names = set(TOKEN_NAME_RE.findall(line))
            frontier |= names
            if line.lstrip().startswith("|"):
                in_rows |= names
    used = set()
    while frontier:
        name = frontier.pop()
        if name in used:
            continue
        used.add(name)
        for fills in (shared, *apps.values()):
            frontier |= set(TOKEN_NAME_RE.findall(fills.get(name, ""))) - used
    for name in sorted(used - set(shared) - set(build.REQUIRED_FILLS)):
        errors.append(f"{{{{{name}}}}} has no default under fills/")
    for name in build.REQUIRED_FILLS:
        if name in shared:
            errors.append(f"fills/{name}.md: every app gives its own {name}, so it has no default")
    app_names = {fills.get("app", "").strip().lower() for fills in apps.values()} - {""}
    for name, text in sorted(shared.items()):
        hits = [m.group(0) for m in CLAUDE_ONLY_RE.finditer(text)] + [m.group(0) for m in APP_TOOL_RE.finditer(text)]
        hits += [n for n in app_names if n in text.lower()]
        if hits:
            errors.append(f"fills/{name}.md names {sorted(set(hits))}, which only one app carries")
    # A fill-in inside a table row has to stay on that row once every fill-in inside it is filled in,
    # for each app and for an app that gives only the three required fill-ins.
    bare = {**shared, **{name: name for name in build.REQUIRED_FILLS}}
    sets = [("the defaults", bare)]
    for app in sorted(apps):
        try:
            sets.append((app, build._fills(app)))
        except build.BuildError as e:
            errors.append(str(e))
    for label, fills in sets:
        for name in sorted(in_rows & set(fills)):
            value = "x" if "{value}" in fills[name] else None
            try:
                text = build._fill_text(name, value, fills, label, "table row")
            except build.BuildError as e:
                errors.append(str(e))
                continue
            if "\n" in text:
                errors.append(f"{{{{{name}}}}} runs over more than one line for {label}, and a table row uses it")
    for app, fills in sorted(apps.items()):
        for name in build.REQUIRED_FILLS:
            if name not in fills:
                errors.append(f"apps/{app}/fills/ gives no {name}")
        for name, text in sorted(fills.items()):
            if name not in used:
                errors.append(f"apps/{app}/fills/{name}.md is used nowhere")
            elif shared.get(name) == text:
                errors.append(f"apps/{app}/fills/{name}.md repeats the default word for word")
    for name in sorted(set(shared) - used):
        errors.append(f"fills/{name}.md is used nowhere")
    return errors, len(shared), {app: len(fills) for app, fills in apps.items()}


def rules_line_errors(texts: dict[str, str], agents: dict[str, str]) -> list[str]:
    """Each agent whose body does not open with its rules line, and each dispatch template in the
    source whose start fill-in has no `Rules:` line naming its agent's file and rules line."""
    errors = []
    for name, text in agents.items():
        body = text.split("\n---\n", 1)[-1].lstrip("\n")
        if not body.startswith(RULES_LINE.format(name=name) + "\n"):
            errors.append(f"agents/{name}.md: its body does not open with {RULES_LINE.format(name=name)!r}")
    templates = 0
    for label, text in texts.items():
        for block in re.findall(r"```text\n(.*?)```", text, flags=re.S):
            lines = [line.strip() for line in block.splitlines()]
            if not lines:
                continue
            if not START_RE.fullmatch(lines[0]):
                # Every dispatch hands its helper the project on a `Project:` line, and no other
                # block does: a block that does is a dispatch, whatever its first line says.
                if any(line.startswith("Project:") for line in lines):
                    errors.append(f"{label}: a dispatch opens with {lines[0]!r}, not a start fill-in")
                continue
            templates += 1
            m = START_RE.fullmatch(lines[0])
            if lines[0] == "{{start-general}}":
                continue
            flat = " ".join(" ".join(lines[1:]).split())
            name = m.group(1)
            if name is None:
                wanted = ("agents/<scope-vocabulary-reader in window 1, scope-reader in window 2>.md",
                          "Plumlayer helper rules: <that same name>.")
            else:
                wanted = (f"agents/{name}.md", RULES_LINE.format(name=name))
            if not flat.startswith("Rules: ") or not all(w in flat.split(" Project:")[0] for w in wanted):
                errors.append(f"{label}: the dispatch starting {lines[0]} carries no Rules line naming {wanted[0]}")
    if templates < 15:
        errors.append(f"only {templates} dispatch templates start a helper through a fill-in, where 15 or more do")
    return errors


def helper_model_errors(texts: dict[str, str], models: dict[str, str]) -> list[str]:
    """Each start of a helper in Codex's package that names no model, or another helper's, and a
    count of starts too low to be the whole package."""
    errors = []
    starts = 0
    for label, text in texts.items():
        for m in re.finditer(r"spawn_agent: (?:the (\S+|<[^>]*>) helper|a fresh general helper),\s*(.*?),\s*fork_turns",
                             text, flags=re.S):
            starts += 1
            helper = m.group(1) or "general"
            if helper.startswith("<"):
                # The window reader is a vocabulary reader or a sheet reader, and both run on one model.
                helper = "scope-reader"
            words = " ".join(m.group(2).split())
            if models.get(helper) != words:
                errors.append(f"{label}: the {helper} helper starts on {words!r}, not its own {models.get(helper)!r}")
    spawns = sum(text.count("spawn_agent: ") for text in texts.values())
    if starts != spawns:
        errors.append(f"{spawns - starts} of {spawns} helper starts in Codex's package name no model")
    if starts < 15:
        errors.append(f"only {starts} helper starts in Codex's package name a model, where 15 or more do")
    return errors


def check_apps(plugin_path: Path, root: Path, result_cls) -> list:
    results = []

    errors = build_errors(root)
    results.append(result_cls(
        "build-in-sync", not errors,
        "; ".join(errors[:12]) + (f" and {len(errors) - 12} more" if len(errors) > 12 else "")
        if errors else "every app's package is what src/ builds, byte for byte, from the same source files",
    ))

    src = root / "src"
    hits = (_hits(_md(src), root) + _hits(_md(root / "fills"), root)
            + _hits(_md(root / "apps" / "codex" / "fills"), root))
    results.append(result_cls(
        "app-neutral-source", not hits,
        "; ".join(hits[:12]) if hits else
        f"{len(_md(src))} source rule files, the default fills and Codex's fills name no step only Claude Code "
        f"can take",
    ))

    errors, count, kept = default_fill_errors(root)
    results.append(result_cls(
        "default-fills", not errors,
        "; ".join(errors[:12]) if errors else
        f"{count} default fills in plain words naming no app or app tool, every fill used, none repeated; "
        + ", ".join(f"{app} gives {n}" for app, n in sorted(kept.items())),
    ))

    codex = root.joinpath(*CODEX_PACKAGE)
    codex_hits = _hits(_md(codex), root) if codex.is_dir() else ["plugins/plumlayer-codex is not built"]
    results.append(result_cls(
        "codex-package", not codex_hits,
        "; ".join(codex_hits[:12]) if codex_hits else
        f"{len(_md(codex))} rule files in Codex's package name no step only Claude Code can take",
    ))

    # Every helper Codex starts runs on the model app.json gives it. The build refuses a helper
    # with none; this reads each start's words in the built package.
    models = _build(root).helper_models("codex") or {}
    codex_texts = ({p.relative_to(codex).as_posix(): p.read_text(encoding="utf-8").replace("\r\n", "\n")
                    for p in _md(codex)} if codex.is_dir() else {})
    errors = helper_model_errors(codex_texts, models) if codex_texts else ["plugins/plumlayer-codex is not built"]
    # The check must refuse a start with its model taken out and one on another helper's model.
    strong = "the question-checker helper, " + models.get("question-checker", "") + ","
    key = next((k for k, v in codex_texts.items() if strong in v), None)
    if key is None:
        errors.append("no start of the question-checker helper names its model, so the breaks did not apply")
    else:
        bare = {**codex_texts, key: codex_texts[key].replace(strong, "the question-checker helper,", 1)}
        swapped = {**codex_texts, key: codex_texts[key].replace(
            strong, "the question-checker helper, " + models["scope-reader"] + ",", 1)}
        refused = sum(bool(helper_model_errors(t, models)) for t in (bare, swapped))
        if refused != 2:
            errors.append(f"only {refused} of 2 breaks refused")
    results.append(result_cls(
        "codex-helper-models", not errors,
        "; ".join(errors[:12]) if errors else
        f"every helper start in Codex's package names the model apps/codex/app.json gives that helper "
        f"({len(models)} helpers), 2 of 2 breaks refused; bound: text only",
    ))

    texts = {p.relative_to(src).as_posix(): p.read_text(encoding="utf-8").replace("\r\n", "\n") for p in _md(src)}
    agents = {Path(k).stem: v for k, v in texts.items() if k.startswith("agents/")}
    errors = rules_line_errors(texts, agents)
    # The check must refuse a template with its Rules line taken out and an agent with its line moved.
    key = "skills/learn-project/SKILL.md"
    broken = {**texts, key: re.sub(r"\nRules: [^\n]*orientation\.md[^`]*?(?=\nProject:)", "", texts[key], count=1)}
    plain = {**texts, key: re.sub(r"\{\{start:orientation\}\}\nRules: [^`]*?(?=\nProject:)",
                                  "Start the orientation helper.", texts[key], count=1)}
    moved = {**agents, "orientation": agents["orientation"].replace("Plumlayer helper rules: orientation.\n", "", 1)}
    refused = sum(bool(rules_line_errors(t, a)) for t, a in ((broken, agents), (texts, moved), (plain, agents)))
    if plain[key] == texts[key]:
        errors.append("the plain-dispatch break did not apply")
    if refused != 3:
        errors.append(f"only {refused} of 3 breaks refused")
    # In Claude Code's package, every block that names a subagent type carries its Rules line.
    for path in _md(root / "plugins" / "plumlayer"):
        for block in re.findall(r"```text\r?\n(.*?)```", path.read_text(encoding="utf-8"), flags=re.S):
            if re.search(r"^\s*subagent_type:", block, re.M) and not re.search(r"^\s*Rules: ", block, re.M):
                errors.append(f"{path.relative_to(root).as_posix()}: a dispatch names a subagent type and no Rules line")
    results.append(result_cls(
        "helper-rules-line", not errors,
        "; ".join(errors[:12]) if errors else
        f"{len(agents)} agent files open with their rules line, every dispatch template in src/ starts its "
        f"helper through a fill-in with a Rules line naming its file, and so does every Claude Code dispatch, "
        f"3 of 3 breaks refused; bound: text only",
    ))
    return results
