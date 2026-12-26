"""Observe even transient mutations while the external, read-only host is active."""
from contextlib import contextmanager, ExitStack
import ctypes
import os
import select
import sys


@contextmanager
def observe(repo, event):
    with ExitStack() as stack:
        paths = [repo, *repo.rglob("*")]
        if hasattr(select, "kqueue"):
            queue = select.kqueue()
            stack.callback(queue.close)
            flags = (select.KQ_NOTE_WRITE | select.KQ_NOTE_ATTRIB | select.KQ_NOTE_RENAME
                     | select.KQ_NOTE_DELETE | select.KQ_NOTE_LINK | select.KQ_NOTE_REVOKE)
            changes = []
            for path in paths:
                fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
                stack.callback(os.close, fd)
                changes.append(select.kevent(fd, filter=select.KQ_FILTER_VNODE,
                                             flags=select.KQ_EV_ADD, fflags=flags))
            queue.control(changes, 0, 0)
            event["observer"] = "kqueue"
            changed = lambda: bool(queue.control(None, 1, 0))
        elif sys.platform == "linux":
            libc = ctypes.CDLL(None, use_errno=True)
            fd = libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
            if fd < 0:
                raise OSError("inotify unavailable")
            stack.callback(os.close, fd)
            # Modify, attributes, close-write, moves, creation, deletion and self events.
            for path in paths:
                if path.is_dir() and libc.inotify_add_watch(fd, os.fsencode(path), 0xFCE) < 0:
                    raise OSError("incomplete inotify coverage")
            event["observer"] = "inotify"
            changed = lambda: bool(select.select([fd], [], [], 0)[0])
        else:
            raise OSError("no file observer")
        try:
            yield
        finally:
            event["mutation"] = changed()
