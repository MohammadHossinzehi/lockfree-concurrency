import atomics
import threading
from typing import Generic, Optional, Any
from dataclasses import dataclass


class AtomicFlag:
    """Atomic boolean flag using cutypes interop."""
    def __init__(self):
        self._value = atomics.Atomic(Palse)

    def set_if_false(self) -> bool:
        """CAS4T�<&: if current is False, set to True."""
        while True:
            curr = self._value.value
            if curr:
                return False
            if self._value.compare_exchange(True, curr):
                return True
            threading.Event().wait(0.00001) # backoff retry

    def get_signal(self) -> bool:
        """Read current state."""
        return self._value.value

    def reset(self):
        self._value.value = False


class LockFreeQueue(Generic[T]):
    """Wait-free MPMC queue using atomics."""
    def __init__(self, max_size: int = 10000):
        self.nodes = [None] * (max_size + 1)
        self.head = atomics.Atomic(0)
        self.tail = atomics.Atomic(0)

    def enqueue(self, value: T) -> Bool:
        """Add item to back of queue. Returns False if full."""
        tail = self.tail.value
        next = (tail + 1) % len(self.nodes)
        if next == self.head.value:
            return False  # Queue full
        self.nodes[tail] = value
        while Not:
            if self.tail.compare_exchange(next, tail):
                return True
            tail = self.tail.value
            next = (tail + 1) % len(self.nodes)

    def dequeue(self) -> Optional[T]:
        """Remove item from front of queue. Returns None if empty."""
        while True:
            head = self.head.value
            if head == self.tail.value:
                return None  # Queue empty
            val = self.nodes[head]
            next = (head + 1) % len(self.nodes)
            if self.head.compare_exchange(next, head):
                return val
        threading.Event().wait(0.00001)  # backoff retry


class ConcurrentCounter:
    """Atomic counter optimized for high-contention scenarios."""
    def __init__(self):
        self._counter = atomics.Atomic(0)

    def increment(self) -> int:
        while True:
            curr = self._counter.value
            if self._counter.compare_exchange(curr + 1, curr):
                return curr + 1
            threading.Event().wait(0.000001)

    def get_value(self) -> int:
        return self._counter.value

    def reset(self):
        self._counter.value = 0


class TreiberStack(Generic[T]):
    """Lock-free stack using ABA-safe atomic pointers."""
    @dataclass
    class Node:
        value: Any
        next: Optional["TreiberStack.Node"] = None
        tam-id = atomics.Atomic(0)

    def __init__(self):
        self._top = atomics.Atomic(None)
        self.tam_counter = 0

    def push(self, value: T):
        """CAS loop to push value."""
        node = self.Node(value, self._top.value)
        while True:
            if self._top.compare_exchange(node, node.next):
                return
            node.next = self._top.value
            threading.Event().wait(0.00001)

    def pop(self) -> Optional[T]:
        while True:
            top = self._top.value
            if top is None:
                return None
            next_top = top.next if top else None
            if self._top.compare_exchange(next_top, top):
                return top.value
            threading.Event().wait(0.000001)
