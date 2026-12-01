"""
app.py: which app's plugin package these helper programs were shipped in.

Every app gets its own package, built from one source, and the packages differ only in their
configuration. A helper program is the same in each, so it reads which app it runs under off the
package's own manifest, the one file only that app's package carries: `.claude-plugin/plugin.json`
for Claude Code, `.codex-plugin/plugin.json` for Codex. A program names the app only where the
user reads it, as the closing report does when the app refused a call.
"""

from __future__ import annotations

from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent
MANIFESTS = (
    ("Claude Code", PACKAGE / ".claude-plugin" / "plugin.json"),
    ("Codex", PACKAGE / ".codex-plugin" / "plugin.json"),
)


def name() -> str:
    """The app this package is for, or `your app` where no manifest is found."""
    return next((app for app, path in MANIFESTS if path.is_file()), "your app")


def manifest() -> Path:
    """This package's manifest, or the Claude Code one's path where none is found."""
    return next((path for _app, path in MANIFESTS if path.is_file()), MANIFESTS[0][1])
