"""The pass lock and the paid-call counter (AD-16; Story 1.11 D5, D6; Story 2.2 D9).

One ``PassGuard`` per application instance (``app.state.pass_guard``). In the supported
single-process deployment that is backend-wide; several worker processes or app instances
would each have their own guard.

The counter is a spending safeguard: it holds how many ``generate`` calls this process has
started in real mode, whatever their outcome, and it only ever grows. It lives in memory, so
a restart begins at 0; it is not a lasting limit on money spent.

Ownership is a usage rule (``threading.Lock`` has no owner): only a caller whose own
``try_acquire()`` returned ``True`` may call ``release()``, exactly once, in ``finally``.
``locked()`` is observational only and must never decide whether to acquire or release. The
same rule covers ``try_count_paid_call``: only the pass that holds the lock calls it, so its
check and its increment cannot interleave with another pass.
"""

import threading


class PassGuard:
    """A non-blocking, non-re-entrant pass lock with the paid-call counter."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._paid_calls = 0

    def try_acquire(self) -> bool:
        """Take the lock without waiting; ``False`` at once when it is already held."""
        return self._lock.acquire(blocking=False)

    def release(self) -> None:
        """Release a held lock; releasing an unheld lock raises ``RuntimeError``."""
        self._lock.release()

    @property
    def paid_calls(self) -> int:
        """How many paid calls this process has started."""
        return self._paid_calls

    def try_count_paid_call(self, cap: int) -> bool:
        """Count one paid call, or return ``False`` when ``cap`` is reached (spending safeguard).

        Call it with the pass lock held, immediately before ``generate``. It raises
        ``RuntimeError`` when nobody holds the lock.
        """
        if not self._lock.locked():
            raise RuntimeError("a paid call is counted only while the pass lock is held")
        if self._paid_calls >= cap:
            return False
        self._paid_calls += 1
        return True

    def locked(self) -> bool:
        """Whether the lock is held at the moment of the call (may be stale at once)."""
        return self._lock.locked()
