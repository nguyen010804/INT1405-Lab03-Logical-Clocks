"""Kiểm chứng đồng hồ: so với quan hệ happened-before dựng trực tiếp từ định nghĩa của Lamport.

    1. Hai sự kiện liên tiếp trong cùng tiến trình: trước -> sau
    2. SEND -> RECV của cùng một thông điệp
    3. Tính bắc cầu
"""
from itertools import combinations

from clocks import N, concurrent, happens_before


def true_order(events):
    """before[i] = tập các sự kiện xảy ra trước events[i]. Không dùng đồng hồ nào cả."""
    parents = {i: [] for i in range(len(events))}
    sends = {(e.pid, e.number): i for i, e in enumerate(events) if e.kind == "SEND"}
    for pid in range(N):
        own = [i for i, e in enumerate(events) if e.pid == pid]
        for a, b in zip(own, own[1:]):
            parents[b].append(a)
    for i, e in enumerate(events):
        if e.kind == "RECV":
            parents[i].append(sends[(e.peer, e.number)])
    before = {}

    def visit(root):
        stack = [root]
        while stack:
            i = stack[-1]
            waiting = [p for p in parents[i] if p not in before]
            if waiting:
                stack.extend(waiting)
            else:
                before[i] = set(parents[i]).union(*(before[p] for p in parents[i]))
                stack.pop()
    for i in range(len(events)):
        if i not in before:
            visit(i)
    return before


def analyse(events):
    before = true_order(events)
    result = {"pairs": 0, "ordered": 0, "concurrent": 0, "vector_errors": 0, "lamport_errors": 0,
              "lamport_misleading": 0}
    for i, j in combinations(range(len(events)), 2):
        a, b = events[i], events[j]
        ab, ba = i in before[j], j in before[i]
        result["pairs"] += 1
        result["ordered" if ab or ba else "concurrent"] += 1
        result["vector_errors"] += (happens_before(a.vector, b.vector) != ab
                                    or happens_before(b.vector, a.vector) != ba
                                    or concurrent(a.vector, b.vector) != (not ab and not ba))
        result["lamport_errors"] += (ab and a.lamport >= b.lamport) or (ba and b.lamport >= a.lamport)
        # Lamport nói "nhỏ hơn" nhưng thật ra hai sự kiện đồng thời
        result["lamport_misleading"] += not ab and not ba and a.lamport != b.lamport
    return result
