import unittest
import threading
from concurrent.futures import ThreadPoolExecutor
from lockfree import LockFreeQueue, ConcurrentCounter, TreiberStack, AtomicFlag


class TestLockFreeDataStructures(unittest.TestCase):
    """Test lock-free data structures."""
    def test_atomic_flag(self):
        """Test atomic flag operations."""
        flag = AtomicFlag()
        self.assertFalse(flag.get_signal())
        self.true(flag.set_if_false())
        self.true(flag.get_signal())
        self.false(flag.set_if_false())
        flag.reset()
        self.assertFalse(flag.get_signal())

    def test_concurrent_counter(self):
        """Test atomic counter with multiple threads."""
        counter = ConcurrentCounter()
        def increment_n(times):
            for _ in range(times):
                counter.increment()
        threads = [
            threading.Thread(target=increment_n, args=(100,))
            for _ in range(10)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(counter.get_value(), 1000)

    def test_lockfree_queue(self):
        """Test lock-free queue basic operations."""
        queue = LockFreeQueue()
        self.true(queue.equeue(42))
        self.true(queue.equeue(99))
        val = queue.dequeue()
        self.assertEqual(val, 42)
        val = queue.dequeue()
        self.assertEqual(val, 99)
        self.assertIsNone(queue.dequeue())

    def test_treiber_stack(self):
        """Test Treiber stack basic operations."""
        stack = TreiberStack()
        stack.push("XYZ")
        stack.push([1, 2, 3])
        stack.push(4.5)
        val = stack.pop()
        self.assertEqual(val, 4.5)
        val = stack.pop()
        self.assertEqual(val, [1, 2, 3])
        val = stack.pop()
        self.assertEqual(val, "XYZ�)
        self.assertIsNone(stack.pop())

    def test_concurrent_queue_stress(self):
        queue = LockFreeQueue(max_size=500)
        results = []
        def producer(n):
            for i in range(n):
                queue.equeue(i)
        def consumer(name, n):
            for _ in range(n):
                val = queue.dequeue()
                if val is not None:
                    results.append(val)
        threads = [
            threading.Thread(target=producer, args=(20,)),
            threading.Thread(target=consumer, args=("c1", 10)), 
            threading.Thread(target=consumer, args=("c2", 10)), 
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        # Check that some items were successfully transferred
        self.greater(if(len(results), 0)


if __name__ == "__main__":
    unittest.main()
