"""Chạy:  python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analysis import analyse
from clocks import Clock, concurrent, happens_before
from main import SAMPLE
from process import simulate


class ClockTest(unittest.TestCase):
    def test_relations(self):
        self.assertTrue(happens_before([1, 0, 0], [2, 1, 0]))
        self.assertFalse(happens_before([1, 0, 0], [1, 0, 0]))
        self.assertTrue(concurrent([0, 0, 1], [2, 1, 0]))
        self.assertFalse(concurrent([1, 0, 0], [1, 0, 0]))

    def test_receive_uses_max_then_increments(self):
        clock = Clock(1)
        clock.vector, clock.lamport = [0, 4, 7], 3
        clock.receive(10, (5, 2, 6))
        self.assertEqual((clock.lamport, clock.vector), (11, [5, 5, 7]))
        clock.receive(2, (1, 1, 1))                     # thông điệp cũ không kéo đồng hồ lùi lại
        self.assertEqual((clock.lamport, clock.vector), (12, [5, 6, 7]))

    def test_stamp_is_a_copy(self):
        clock = Clock(0)
        clock.stamp()[1][0] = 99
        self.assertEqual(clock.vector, [0, 0, 0])


class SimulationTest(unittest.TestCase):
    def test_trace_from_assignment(self):
        events = simulate(SAMPLE)
        got = {(e.pid, e.kind): (e.lamport, list(e.vector)) for e in events}
        self.assertEqual(got[0, "LOCAL"], (1, [1, 0, 0]))
        self.assertEqual(got[0, "SEND"], (2, [2, 0, 0]))
        self.assertEqual(got[1, "RECV"], (3, [2, 1, 0]))
        self.assertEqual(got[2, "LOCAL"], (1, [0, 0, 1]))
        conflicts = [(e.pid, e.peer, e.conflict) for e in events if e.conflict]
        self.assertEqual(conflicts, [(2, 1, ((0, 0, 1), (2, 2, 0)))])

    def test_random_runs_match_definition(self):
        for seed in range(15):
            events = simulate(events=30, seed=seed, pace=0.0003)
            sends = sum(e.kind == "SEND" for e in events)
            self.assertEqual(sends, sum(e.kind == "RECV" for e in events))      # không mất thông điệp
            result = analyse(events)
            self.assertEqual((result["vector_errors"], result["lamport_errors"]), (0, 0))

    def test_checker_catches_wrong_clock(self):
        """Bộ kiểm chứng phải báo lỗi khi đồng hồ sai, nếu không nó vô dụng."""
        from dataclasses import replace
        events = simulate(SAMPLE)
        i = next(i for i, e in enumerate(events) if e.kind == "RECV")
        events[i] = replace(events[i], vector=(0, 1, 0), lamport=1)
        result = analyse(events)
        self.assertGreater(result["vector_errors"], 0)
        self.assertGreater(result["lamport_errors"], 0)


if __name__ == "__main__":
    unittest.main()
