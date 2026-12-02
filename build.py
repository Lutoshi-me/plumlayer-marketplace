"""
build.py: write one plugin package per app from the one source.

    python build.py            write every app's package
    python build.py --check    write nothing; exit 1 naming each file a package lacks, carries
                               extra, or holds differently from what the source builds

Every skill, agent rule and helper program is written once, under `src/`, the same for every
app. Each app is one folder under `apps/`:

    apps/<app>/app.json   where its package goes, and each agent's settings lines for that app
    apps/<app>/files/     its configuration, copied into the package as it is (its manifest, its
                          server connection, and for Claude Code its hooks)
    apps/<app>/fills/     the app's own words for a fill-in, only where the app works differently
                          from the default: how it starts and waits on a helper, what it cannot do

A fill-in is written in the source as `{{name}}`, or `{{name:value}}` where the fill's text
carries `{value}`. `fills/<name>.md` at the repo root holds its default, plain words any app can
follow, and an app's `apps/<app>/fills/<name>.md`, where there is one, takes its place for that
app. Three fill-ins have no default and every app gives them: `app` (its name), `version-cmd` (the
command that prints its version) and `version-number` (the oldest version the plugin runs on). A
fill's text may itself carry fill-ins, so a default can leave one small piece, such as how the app
waits on a helper, to each app. The build puts the fill's text in its place, less the file's last
newline. A fill-in alone on its line whose text is empty takes the line with it, and the blank
line after it; one alone on an indented line indents each of its own lines the same. A fill's lines
take the line ending of the file they go into. A fill-in the app has no file for stops the build,
and so does a `{{` left in any package.

Where an app's start of a helper names the model that helper runs on, its fill's text carries
`{model}` (the helper its value names) or `{model:<helper>}`, and `app.json` gives the words for each
under `helper models`, one for every agent and one for `general`, the helper started with no rules
file of its own. An app whose helpers start on models its agent files name gives no `helper models`.

An agent file under `src/agents/` carries `name` and `description` in its frontmatter, the
same for every app. The build adds the lines `app.json` gives that agent under `agent settings`
(its model and tool list) at the end of the frontmatter, so a package differs from another only in
its configuration and its fill-ins.

`copies.json` at the repo root names passages the build copies word for word from one source
file into another: for each file it copies into, a list of entries, each with the `heading` the
copy goes under, the source file it comes `from` (a path under `src/`), and two patterns, `start`
and `end`, each matching exactly one line of that file. A passage is the lines from the `start`
line to the line before the `end` line, its trailing blank lines dropped. The file it goes into
holds the line `{{copied-rules}}` once, alone, and the build puts in its place, for each entry in
order, the heading, a blank line, the passage, and a blank line between one entry and the next.
The copy is taken from the source text before its fill-ins are filled in, so each app's package
carries that app's own words in both places. A file may be both a source and a file copied into,
as the manual reader and the review copy passages from each other: a passage is always cut from
its source's own text as written under `src/`, the marker line still in it and no copied passage
put in, so nothing is copied twice and the order the files are built in changes nothing. A pattern
that matches no line or several, an `end` at or before its `start`, a marker left in a file the
table does not name, and a marker inside a passage each stop the build.

`VERSION` holds the plugin's version. The build writes it into every manifest it copies that
carries a `version` field, and into both version fields of `.claude-plugin/marketplace.json`.

Standard library only. The build runs on the computer that releases the plugin, never on an
estimator's.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src"
APPS = ROOT / "apps"
DEFAULT_FILLS = ROOT / "fills"
# Fill-ins every app gives, since no words would do for all of them.
REQUIRED_FILLS = ("app", "version-cmd", "version-number")
# How deep a fill-in may sit inside another's text.
FILL_DEPTH = 3
VERSION_FILE = ROOT / "VERSION"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
# Passages copied word for word from one source file into another, and the line they go in place of.
COPIES = ROOT / "copies.json"
COPY_MARK = "{{copied-rules}}"
COPY_KEYS = ("heading", "from", "start", "end")

# Files a fill-in is expanded in: the skills and agent rules. A helper program is copied byte for
# byte, since its own braces are code; it reads which app it runs in off the package manifest.
TEXT_SUFFIXES = {".md"}
# Never copied into a package.
SKIPPED_PARTS = {"__pycache__"}
SKIPPED_SUFFIXES = {".pyc"}

TOKEN_RE = re.compile(r"\{\{([a-z][a-z0-9-]*)(?::([^{}\n]+?))?\}\}")
# A helper's model in a fill's text: `{model}` for the helper the fill-in's value names, or
# `{model:<helper>}` for a named one, filled from the app's `helper models` in its `app.json`.
MODEL_RE = re.compile(r"\{model(?::([a-z][a-z0-9-]*))?\}")
# The helper models key for a helper started with no rules file of its own.
GENERAL_HELPER = "general"
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")


class BuildError(Exception):
    pass


def _version() -> str:
    version = VERSION_FILE.read_bytes().decode("utf-8").strip()
    if not VERSION_RE.match(version):
        raise BuildError(f"VERSION reads {version!r}, which is no X.Y.Z version")
    return version


def _apps() -> list[tuple[str, dict]]:
    found = []
    for folder in sorted(p for p in APPS.iterdir() if p.is_dir()):
        config = json.loads((folder / "app.json").read_text(encoding="utf-8"))
        for key in ("package", "agent settings"):
            if key not in config:
                raise BuildError(f"apps/{folder.name}/app.json has no {key!r}")
        found.append((folder.name, config))
    if not found:
        raise BuildError("apps/ holds no app")
    return found


def helper_models(app: str) -> dict[str, str] | None:
    """The app's words naming each helper's model, by helper, or None where it gives no
    `helper models` at all."""
    path = APPS / app / "app.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8")).get("helper models")


def _read_fills(folder: Path) -> dict[str, str]:
    fills = {}
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        fills[path.stem] = text[:-1] if text.endswith("\n") else text
    return fills


def defaults() -> dict[str, str]:
    return _read_fills(DEFAULT_FILLS)


def own_fills(app: str) -> dict[str, str]:
    return _read_fills(APPS / app / "fills")


def _fills(app: str) -> dict[str, str]:
    """Every fill-in for one app: the defaults, with the app's own words in place of any it gives."""
    shared = defaults()
    for name in REQUIRED_FILLS:
        if name in shared:
            raise BuildError(f"fills/{name}.md: {name} has no default; every app gives its own")
    fills = {**shared, **own_fills(app)}
    missing = [name for name in REQUIRED_FILLS if name not in fills]
    if missing:
        raise BuildError(f"apps/{app}/fills/ gives no {', '.join(missing)}")
    return fills


def _fill_text(name: str, value: str | None, fills: dict[str, str], app: str, where: str, depth: int = 0) -> str:
    """One fill-in's words for the app, with any fill-in inside them filled in too."""
    if name not in fills:
        raise BuildError(f"{where}: fill-in {{{{{name}}}}} has no fills/{name}.md and no apps/{app}/fills/{name}.md")
    fill = fills[name]
    if value is not None:
        if "{value}" not in fill:
            raise BuildError(f"{where}: fill-in {name} takes no value, and is given {value!r}")
        fill = fill.replace("{value}", value)
    elif "{value}" in fill:
        raise BuildError(f"{where}: fill-in {name} needs a value, as {{{{{name}:<value>}}}}")
    if MODEL_RE.search(fill):
        models = helper_models(app) or {}

        def model(match: re.Match) -> str:
            helper = match.group(1) or value
            if helper is None:
                raise BuildError(f"{where}: fill-in {name} names {{model}} and is given no helper")
            if helper not in models:
                raise BuildError(f"{where}: apps/{app}/app.json gives no helper model for {helper}")
            return models[helper]

        fill = MODEL_RE.sub(model, fill)
    if TOKEN_RE.search(fill):
        if depth >= FILL_DEPTH:
            raise BuildError(f"{where}: fill-in {name} sits more than {FILL_DEPTH} deep in other fill-ins")
        # A fill-in inside a fill's text is filled in the way the source's are, so one alone on an
        # indented line keeps the indent and an empty one alone on its line takes the line.
        fill = expand(fill, fills, app, f"{where} in {name}", depth + 1)
    return fill


def expand(text: str, fills: dict[str, str], app: str, where: str, depth: int = 0) -> str:
    """The text with each fill-in replaced by the app's words for it."""

    def one(match: re.Match) -> str:
        return _fill_text(match.group(1), match.group(2), fills, app, where, depth).replace("\n", newline)

    # A fill's own lines take the line ending of the file they go into.
    newline = "\r\n" if "\r\n" in text else "\n"
    out = []
    dropped = False
    for line in text.splitlines(keepends=True):
        body = line.rstrip("\r\n")
        alone = TOKEN_RE.fullmatch(body.strip())
        if alone and one(alone) == "":
            # An empty fill-in alone on its line takes the line, and the blank line after it.
            dropped = True
            continue
        if dropped and not body.strip():
            dropped = False
            continue
        dropped = False
        if alone:
            # A fill-in alone on an indented line, as in an indented dispatch block, indents each
            # of its own lines the same.
            indent = body[: len(body) - len(body.lstrip())]
            line = indent + one(alone).replace(newline, newline + indent) + line[len(body):]
            out.append(line)
            continue
        out.append(TOKEN_RE.sub(one, line))
    result = "".join(out)
    if "{{" in result:
        at = result.index("{{")
        line = result.count("\n", 0, at) + 1
        raise BuildError(f"{where}:{line}: a `{{{{` is left after the fill-ins: {result[at:at + 60]!r}")
    return result


def _agent(text: str, settings: str, where: str) -> str:
    """An agent file with the app's settings lines added at the end of its frontmatter."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        raise BuildError(f"{where}: an agent file opens with its frontmatter")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"), None)
    if end is None:
        raise BuildError(f"{where}: its frontmatter is never closed")
    newline = "\r\n" if lines[0].endswith("\r\n") else "\n"
    added = "".join(line + newline for line in settings.splitlines()) if settings else ""
    return "".join(lines[:end]) + added + "".join(lines[end:])


def _copy_table() -> dict[str, list[dict]]:
    """`copies.json`: for each file a passage is copied into, its entries in order."""
    if not COPIES.is_file():
        return {}
    table = json.loads(COPIES.read_text(encoding="utf-8"))
    if not isinstance(table, dict):
        raise BuildError("copies.json holds no table of the files passages are copied into")
    for rel, entries in table.items():
        if not isinstance(entries, list) or not entries:
            raise BuildError(f"copies.json: {rel} names no passage")
        for number, entry in enumerate(entries, 1):
            missing = [key for key in COPY_KEYS if not isinstance(entry, dict) or not isinstance(entry.get(key), str)
                       or not entry[key]]
            if missing:
                raise BuildError(f"copies.json: {rel}: entry {number} gives no {', '.join(missing)}")
    return table


def _one(lines: list[str], pattern: str, where: str) -> int:
    """The index of the one line `pattern` matches."""
    found = [i for i, line in enumerate(lines) if re.search(pattern, line)]
    if len(found) != 1:
        raise BuildError(f"{where}: `{pattern}` matches {len(found)} lines")
    return found[0]


def passage(source: str, entry: dict, where: str) -> list[str]:
    """The lines of one copied passage, cut from its source's text: the `start` line to the line
    before the `end` line, its trailing blank lines dropped."""
    lines = source.splitlines()
    start = _one(lines, entry["start"], f"{where} of {entry['from']}")
    end = _one(lines, entry["end"], f"{where} of {entry['from']}")
    if end <= start:
        raise BuildError(f"{where}: `{entry['end']}` comes at or before `{entry['start']}` in {entry['from']}")
    cut = lines[start:end]
    while cut and not cut[-1].strip():
        cut.pop()
    if any(COPY_MARK in line for line in cut):
        raise BuildError(f"{where}: the passage from {entry['from']} holds {COPY_MARK}")
    return cut


def with_copies(rel: str, text: str, entries: list[dict], sources: dict[str, str]) -> str:
    """The text with its one `{{copied-rules}}` line replaced by each entry's heading and passage."""
    where = f"copies.json: {rel}"
    marks = [i for i, line in enumerate(text.splitlines()) if line.strip() == COPY_MARK]
    if len(marks) != 1 or text.count(COPY_MARK) != 1:
        raise BuildError(f"{where}: src/{rel} holds {text.count(COPY_MARK)} {COPY_MARK}, not one alone on its line")
    block: list[str] = []
    for entry in entries:
        if entry["from"] not in sources:
            raise BuildError(f"{where}: {entry['from']} is no file of the source")
        # A source that is itself a file copied into is cut from its own raw text, its marker line
        # in place and no passage put in (`sources` is raw), and `passage` refuses a cut that holds
        # the marker, so no passage is copied twice.
        if block:
            block.append("")
        block += [entry["heading"], ""] + passage(sources[entry["from"]], entry, where)
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines(keepends=True)
    line = lines[marks[0]]
    lines[marks[0]] = newline.join(block) + line[len(line.rstrip("\r\n")):]
    return "".join(lines)


def _stamp(data: bytes, version: str, where: str) -> bytes:
    """A manifest with its `version` field set to the plugin's version, its layout kept."""
    text = data.decode("utf-8")
    stamped, count = re.subn(r'("version"\s*:\s*)"[^"]*"', rf'\g<1>"{version}"', text)
    if count > 1:
        raise BuildError(f"{where}: more than one version field")
    return stamped.encode("utf-8")


def _files(base: Path) -> list[Path]:
    return sorted(
        p for p in base.rglob("*")
        if p.is_file() and not SKIPPED_PARTS.intersection(p.parts) and p.suffix not in SKIPPED_SUFFIXES
    )


def package(app: str, config: dict, version: str) -> dict[str, bytes]:
    """Every file of one app's package, by its path inside the package."""
    fills = _fills(app)
    out: dict[str, bytes] = {}
    settings = config["agent settings"]
    agents_seen = set()
    copies = _copy_table()
    sources = {
        path.relative_to(SOURCE).as_posix(): path.read_bytes().decode("utf-8")
        for path in _files(SOURCE) if path.suffix in TEXT_SUFFIXES
    }
    unknown = sorted(set(copies) - set(sources))
    if unknown:
        raise BuildError(f"copies.json names files the source has not: {unknown}")
    for path in _files(SOURCE):
        rel = path.relative_to(SOURCE).as_posix()
        data = path.read_bytes()
        if path.suffix in TEXT_SUFFIXES:
            raw = sources[rel]
            if rel in copies:
                raw = with_copies(rel, raw, copies[rel], sources)
            elif COPY_MARK in raw:
                raise BuildError(f"src/{rel} holds {COPY_MARK}, and copies.json names no passage for it")
            text = expand(raw, fills, app, f"src/{rel}")
            if rel.startswith("agents/") and rel.endswith(".md"):
                name = path.stem
                if name not in settings:
                    raise BuildError(f"apps/{app}/app.json gives no agent settings for {name}")
                agents_seen.add(name)
                text = _agent(text, settings[name], f"src/{rel}")
            data = text.encode("utf-8")
        out[rel] = data
    extra = set(settings) - agents_seen
    if extra:
        raise BuildError(f"apps/{app}/app.json gives settings for agents the source has not: {sorted(extra)}")
    models = helper_models(app)
    if models is not None:
        # An app that names helpers' models names one for every helper, and only for helpers.
        empty = sorted(helper for helper, words in models.items() if not str(words).strip())
        if empty:
            raise BuildError(f"apps/{app}/app.json gives an empty helper model for {empty}")
        unknown = set(models) - agents_seen - {GENERAL_HELPER}
        if unknown:
            raise BuildError(f"apps/{app}/app.json gives helper models for helpers the source has not: {sorted(unknown)}")
        missing = (agents_seen | {GENERAL_HELPER}) - set(models)
        if missing:
            raise BuildError(f"apps/{app}/app.json gives no helper model for {sorted(missing)}")
    files = APPS / app / "files"
    for path in _files(files):
        rel = path.relative_to(files).as_posix()
        if rel in out:
            raise BuildError(f"apps/{app}/files/{rel} would replace a file of the source")
        data = path.read_bytes()
        if path.suffix == ".json" and b'"version"' in data:
            data = _stamp(data, version, f"apps/{app}/files/{rel}")
        out[rel] = data
    return out


def marketplace(version: str) -> bytes:
    text = MARKETPLACE.read_bytes().decode("utf-8")
    stamped, count = re.subn(r'("version"\s*:\s*)"[^"]*"', rf'\g<1>"{version}"', text)
    if count != 2:
        raise BuildError(".claude-plugin/marketplace.json carries other than two version fields")
    return stamped.encode("utf-8")


def _on_disk(folder: Path) -> dict[str, bytes]:
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in _files(folder)}


def differences(app: str, config: dict, version: str) -> list[str]:
    target = ROOT / config["package"]
    built = package(app, config, version)
    have = _on_disk(target)
    found = []
    for rel in sorted(set(built) | set(have)):
        if rel not in have:
            found.append(f"{config['package']}/{rel}: missing")
        elif rel not in built:
            found.append(f"{config['package']}/{rel}: not built from the source")
        elif have[rel] != built[rel]:
            found.append(f"{config['package']}/{rel}: differs from what the source builds")
    return found


def write(app: str, config: dict, version: str) -> int:
    target = ROOT / config["package"]
    built = package(app, config, version)
    have = _on_disk(target)
    for rel in set(have) - set(built):
        (target / rel).unlink()
    for rel, data in built.items():
        path = target / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if have.get(rel) != data:
            path.write_bytes(data)
    for folder in sorted((p for p in target.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
        if not any(folder.iterdir()):
            folder.rmdir()
    return len(built)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write one plugin package per app from source/.")
    parser.add_argument("--check", action="store_true", help="write nothing; name each difference")
    args = parser.parse_args(argv)
    try:
        version = _version()
        apps = _apps()
        if args.check:
            found = []
            for app, config in apps:
                found += differences(app, config, version)
            if MARKETPLACE.read_bytes() != marketplace(version):
                found.append(".claude-plugin/marketplace.json: its versions are not VERSION")
            for line in found:
                print(line)
            if found:
                print(f"{len(found)} files differ from the source; run `python build.py`.")
                return 1
            print(f"every package matches the source at {version}")
            return 0
        for app, config in apps:
            count = write(app, config, version)
            print(f"{config['package']}: {count} files for {app}")
        MARKETPLACE.write_bytes(marketplace(version))
        return 0
    except BuildError as e:
        print(f"build stopped: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
