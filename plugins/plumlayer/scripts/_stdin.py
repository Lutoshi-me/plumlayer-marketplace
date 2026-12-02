"""
_stdin.py: the lines a helper step is handed on standard input, or word that none were.

A step takes its lines on standard input, through a quoted heredoc or a here-string. Where nothing
is piped in, it refuses the call with one line, so a command sent with no input never stays open
in the background:

- a terminal is nothing piped in, refused at once;
- a file, `/dev/null` among them, is read whole, and an empty one is nothing piped in;
- a pipe is read once data is on it, and is nothing piped in where it is closed with nothing on
  it, or where it stays open with nothing on it for WAIT_SECONDS. A shell that hands a command a
  pipe it never writes to or closes, as an agent's shell can, is the last case: the step waits
  WAIT_SECONDS, then refuses. On Windows the pipe is looked at without reading it, so an open pipe
  with no writer sending blocks nothing.

Once data is on the pipe, the step reads to its end: input that starts and then stalls with the
pipe left open is waited for.

Each step checks its own arguments before it calls `piped`, so a call it would refuse anyway is
refused without looking at standard input at all.

Not a helper of its own: run.sh and run.ps1 refuse a program whose name starts with `_`.
"""

from __future__ import annotations

import os
import stat
import sys
import time

# How long a pipe may stay open with nothing on it before a step takes it as nothing piped in. A
# heredoc or a here-string is most often on the pipe before the step starts reading, but a writer
# slow to start (a loaded machine, a shell that starts its writer late) can be later, and a refusal
# of real input costs a read more than this wait does on a pipe no one writes to.
WAIT_SECONDS = 2.0
_POLL_SECONDS = 0.02


class NothingPiped(Exception):
    """Nothing came on standard input: a terminal, an empty file, or an empty or silent pipe."""


def _has_data(fd: int, mode: int, wait: float) -> bool:
    """Whether standard input other than a file carries data, or has been closed, within `wait` seconds."""
    if os.name == "nt":
        if not stat.S_ISFIFO(mode):
            # A device that is no terminal, such as NUL, answers a read at once.
            return True
        import _winapi
        import msvcrt

        handle = msvcrt.get_osfhandle(fd)
        deadline = time.monotonic() + wait
        while True:
            try:
                available, _left = _winapi.PeekNamedPipe(handle, 0)
            except OSError:
                # The writer closed the pipe: a read now returns what is left, or nothing, at once.
                return True
            if available:
                return True
            if time.monotonic() >= deadline:
                return False
            time.sleep(_POLL_SECONDS)
    import select

    ready, _w, _x = select.select([fd], [], [], wait)
    return bool(ready)


def piped(wait: float = WAIT_SECONDS) -> bytes:
    """
    The bytes piped in on standard input, read to their end. Raises NothingPiped where nothing is:
    a terminal, an empty file, or a pipe closed empty or left open with no data for `wait` seconds.
    """
    try:
        fd = sys.stdin.fileno()
        if os.isatty(fd):
            raise NothingPiped
        mode = os.fstat(fd).st_mode
    except (AttributeError, OSError, ValueError):
        raise NothingPiped from None
    if not stat.S_ISREG(mode) and not _has_data(fd, mode, wait):
        raise NothingPiped
    data = sys.stdin.buffer.read()
    if not data:
        raise NothingPiped
    return data


def piped_text(wait: float = WAIT_SECONDS) -> str:
    """`piped` as UTF-8 text, a byte order mark dropped. Raises UnicodeDecodeError on other bytes."""
    text = piped(wait).decode("utf-8")
    return text[1:] if text.startswith("﻿") else text
