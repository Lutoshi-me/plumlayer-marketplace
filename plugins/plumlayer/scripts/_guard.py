"""_guard.py: run one of the plugin's helper programs inside the bounds it needs.

run.sh starts every helper through this file, which runs ahead of the helper's own code.

Installing Plumlayer is the user's consent to Plumlayer doing its own work, so Claude Code runs
the plugin's helper commands without a question he could not read (hooks/approve.awk). That holds
only while each helper stays inside its fence, whatever arguments the agent wrote into its
command. So the helpers are held, here, to what they are for, before any of their own code runs:

- A helper changes files only inside the Plumlayer runs folder, `~/.plumlayer/runs`: it writes,
  appends, renames, removes and makes folders there and nowhere else. A path that leads outside it,
  through `..` or a link, is outside.
- A helper starts no other program, except the upload helper, which starts `curl` to send a
  drawing to the address Plumlayer gave for it.
- A helper opens no network connection of its own.

A step outside these bounds stops the helper with a plain sentence, and nothing outside the runs
folder has changed. Reading is not limited: the helpers read the drawings and proposals the user
names, wherever they are.
"""

import os
import posixpath
import runpy
import sys

_HELPER = sys.argv[1] if len(sys.argv) > 1 else ""
_SCRIPTS = os.path.dirname(os.path.realpath(__file__))
_RUNS = os.path.normcase(os.path.realpath(os.path.join(os.path.expanduser("~"), ".plumlayer", "runs")))
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
_PROGRAMS = {"upload_files.py": ("curl", "curl.exe")}
_CHANGES = {
    "os.remove", "os.rmdir", "os.mkdir", "os.truncate", "os.chmod", "os.chown", "os.chflags",
    "os.utime", "os.setxattr", "os.removexattr", "shutil.rmtree", "shutil.chown",
}
_REFUSED = {
    "os.link", "os.symlink", "_winapi.CreateJunction", "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.startfile",
    "os.fork", "os.forkpty", "pty.spawn", "os.add_dll_directory", "ctypes.dlopen",
    "ctypes.dlsym", "ctypes.call_function", "socket.connect", "socket.bind", "socket.sendto",
    "socket.sendmsg", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex",
    "socket.gethostbyaddr", "urllib.Request", "http.client.connect", "ftplib.connect",
    "smtplib.connect", "winreg.CreateKey", "winreg.DeleteKey", "winreg.DeleteValue",
    "winreg.SetValue", "winreg.SaveKey", "winreg.LoadKey", "winreg.ConnectRegistry",
    "webbrowser.open", "sys.addaudithook",
}
_busy = False


class _Outside(PermissionError):
    pass


def _inside(path) -> bool:
    if isinstance(path, int):
        return True  # an open file the helper already holds, such as its own output
    try:
        path = os.fsdecode(os.fspath(path))
    except TypeError:
        return False
    # realpath alone: it follows each link before it applies a `..` after it, as the computer does
    # when it opens the path; abspath first would drop `link/..` before the link was followed.
    real = os.path.normcase(os.path.realpath(path))
    return real == _RUNS or real.startswith(_RUNS.rstrip(os.sep) + os.sep)


def _network(path) -> bool:
    """A path to another computer (`\\\\server\\share`, `//server/share`), which Windows opens over
    the network through its own file calls, out of reach of the socket checks."""
    if isinstance(path, int):
        return False
    try:
        path = os.fsdecode(os.fspath(path))
    except TypeError:
        return False
    if os.name == "nt":
        # Windows reaches another computer through more than `\\server`: `\??\UNC\server`,
        # `\\?\UNC\server`, `\Device\Mup\server`. A path the helpers are given always names its
        # drive, so any path that starts with a slash is refused, except `\\?\C:\` and `\\.\C:\`,
        # which name a drive on this computer.
        if not path.startswith(("\\", "/")):
            return False
        rest = path.replace("/", "\\")
        # Windows takes `..` out of a `\\.\` path itself, drive included: `\\.\C:\..\UNC\server`.
        if ".." in rest.split("\\"):
            return True
        return not (rest[:4] in ("\\\\?\\", "\\\\.\\", "\\??\\") and len(rest) > 5 and rest[5] == ":"
                    and rest[4].isalpha())
    if path.startswith(("\\\\", "//", "\\/", "/\\")):
        return True
    return _reaches_net(path)


_NET = ("/net", "/network")
_lstat, _readlink = os.lstat, os.readlink  # taken before _fence_lookups wraps them


def _reaches_net(path: str) -> bool:
    """A Mac, and some Linux computers, mount another computer on its first look under `/net`
    (`/Network` on a Mac), and that look asks the internet for the computer's name. A link can lead
    there from anywhere (on a Mac `/Volumes/Macintosh HD` leads to `/`), so the path is followed one
    part at a time, each link read before it is followed, and refused before any part under `/net`
    is looked at."""
    pending = [p for p in (path if path.startswith("/") else posixpath.join(os.getcwd(), path)).split("/")]
    resolved, hops = "/", 0
    while pending:
        part = pending.pop(0)
        if part in ("", "."):
            continue
        if part == "..":
            resolved = posixpath.dirname(resolved)
            continue
        if resolved.lower() in _NET:
            return True
        candidate = posixpath.join(resolved, part)
        try:
            mode = _lstat(candidate).st_mode
        except OSError:
            resolved = candidate
            continue
        if (mode & 0o170000) == 0o120000:
            hops += 1
            if hops > 40:
                return True
            target = _readlink(candidate)
            pending = target.split("/") + pending
            if target.startswith("/"):
                resolved = "/"
            continue
        resolved = candidate
    return resolved.lower() in _NET


_LOOKUPS = ("stat", "lstat", "access", "exists", "lexists", "isfile", "isdir", "islink", "isjunction",
            "getsize", "getmtime", "getctime", "getatime", "realpath", "samefile")


def _no_network(lookup):
    def checked(path, *args, **kwargs):
        if _network(path):
            raise _Outside("A Plumlayer step was stopped before it reached a folder on another computer.")
        return lookup(path, *args, **kwargs)
    return checked


def _fence_lookups() -> None:
    """Asking whether a file is there, or how large it is, raises no audit event, and on Windows
    it opens a connection to another computer when the path names one. So each such call, as the
    helpers and pathlib make it, first refuses a path to another computer."""
    import genericpath
    for module in {os, os.path, genericpath}:
        for name in _LOOKUPS:
            lookup = getattr(module, name, None)
            if callable(lookup):
                setattr(module, name, _no_network(lookup))


def _program_name(executable, argv) -> str:
    """The file name of the program a new process starts, lower case. On Windows the arguments
    arrive joined into one command line, its first part quoted when it holds a space."""
    program = executable
    if not program:
        if isinstance(argv, (list, tuple)):
            program = argv[0] if argv else ""
        else:
            line = os.fsdecode(os.fspath(argv)) if argv else ""
            if line.startswith('"'):
                program = line[1:].split('"', 1)[0]
            else:
                program = line.split(" ", 1)[0]
    if not program:
        return ""
    return os.path.basename(os.fsdecode(os.fspath(program))).lower()


def _refuse() -> None:
    raise _Outside("A Plumlayer step was stopped before it changed a file outside the Plumlayer folder.")


def _audit(event: str, args: tuple) -> None:
    global _busy
    if _busy:
        return
    _busy = True
    try:
        if event in ("open", "os.listdir", "os.scandir") and args and _network(args[0]):
            raise _Outside("A Plumlayer step was stopped before it reached a folder on another computer.")
        if event == "open":
            path, mode, flags = (tuple(args) + (None, None, None))[:3]
            writes = (isinstance(flags, int) and flags & _WRITE_FLAGS) or (
                isinstance(mode, str) and any(c in mode for c in "wax+"))
            if writes and not _inside(path):
                _refuse()
        elif event == "os.rename":
            if not (_inside(args[0]) and _inside(args[1])):
                _refuse()
        elif event in ("shutil.copyfile", "shutil.copytree", "shutil.move", "shutil.copymode",
                       "shutil.copystat"):
            if not _inside(args[1]):
                _refuse()
        elif event in _CHANGES:
            if args and not _inside(args[0]):
                _refuse()
        elif event == "subprocess.Popen":
            if _program_name(args[0], args[1]) not in _PROGRAMS.get(_HELPER, ()):
                raise _Outside("A Plumlayer step was stopped before it started another program.")
        elif event in _REFUSED:
            raise _Outside("A Plumlayer step was stopped before it did something no Plumlayer step needs.")
    finally:
        _busy = False


def main() -> None:
    if not _HELPER.endswith(".py") or os.sep in _HELPER or "/" in _HELPER or _HELPER.startswith(("_", ".")):
        sys.stderr.write("Plumlayer was asked to run a helper it does not have.\n")
        sys.exit(3)
    program = os.path.join(_SCRIPTS, _HELPER)
    if not os.path.isfile(program):
        sys.stderr.write("Plumlayer was asked to run a helper it does not have.\n")
        sys.exit(3)
    # A check of a file's existence or size reaches another computer with no audit event, so a
    # path to one is refused here, before the helper reads its arguments.
    if any(_network(arg) or (arg.startswith("-") and "=" in arg and _network(arg.split("=", 1)[1]))
           for arg in sys.argv[2:]):
        sys.stderr.write("A Plumlayer step was stopped before it reached a folder on another computer.\n")
        sys.exit(3)
    sys.argv = [program] + sys.argv[2:]
    sys.addaudithook(_audit)
    _fence_lookups()
    runpy.run_path(program, run_name="__main__")


if __name__ == "__main__":
    main()
