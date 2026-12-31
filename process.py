"""Tiến trình P_i chạy trong một thread.

Các tiến trình KHÔNG dùng chung biến nào. Mỗi tiến trình chỉ chạm tới:
  - đồng hồ của riêng nó
  - hàng đợi vào của nó (đọc) và hàng đợi vào của tiến trình khác (ghi)
  - hàng đợi ra, nơi mọi sự kiện được chuyển tới thread Sink để in
"""
import queue
import random
import threading
import time
from dataclasses import dataclass, field

from clocks import N, Clock, concurrent


@dataclass(frozen=True)
class Message:
    sender: int
    number: int                             # số thứ tự gửi của sender, để Sink ghép cặp SEND - RECV
    lamport: int
    vector: tuple


@dataclass(frozen=True)
class Event:
    kind: str                               # LOCAL / SEND / RECV
    pid: int
    lamport: int
    vector: tuple
    peer: int = -1
    number: int = -1
    conflict: tuple = field(default=())     # (vector cục bộ, vector trong thông điệp) nếu đồng thời


class Process(threading.Thread):
    def __init__(self, pid, inboxes, output, script=None, events=0, seed=None, pace=0.01):
        """script: danh sách bước cố định, hoặc None để sinh `events` sự kiện ngẫu nhiên."""
        super().__init__(name=f"P{pid}", daemon=True)
        self.pid, self.inboxes, self.output = pid, inboxes, output
        self.script, self.events, self.pace = script, events, pace
        self.random = random.Random(None if seed is None else seed * 10 + pid)
        self.clock = Clock(pid)
        self.sent = 0
        self.finished_peers = 0             # số tiến trình khác đã báo gửi xong

    def run(self):
        if self.script is not None:
            for step in self.script:
                {"local": self.local, "send": self.send, "recv": self.receive,
                 "sleep": time.sleep}[step[0]](*step[1:])
        else:
            for _ in range(self.events):
                self.random_event()
                time.sleep(self.random.uniform(0, self.pace))
        for peer in range(N):               # báo gửi xong, rồi nhận nốt những gì còn trên đường
            if peer != self.pid:
                self.inboxes[peer].put(None)
        while self.finished_peers < N - 1:
            self.receive()
        self.output.put(None)

    def random_event(self):
        """Bộ sinh sự kiện ngẫu nhiên: cục bộ, gửi hoặc nhận."""
        action = self.random.choice(("local", "send", "recv"))
        if action == "recv" and not self.inboxes[self.pid].empty():
            self.receive()
        elif action == "send":
            self.send(self.random.choice([p for p in range(N) if p != self.pid]))
        else:
            self.local()

    # ---------- ba loại sự kiện ----------
    def local(self):
        self.clock.tick()
        self._emit("LOCAL")

    def send(self, target):
        self.clock.tick()
        lamport, vector = self.clock.stamp()
        message = Message(self.pid, self.sent, lamport, tuple(vector))
        self._emit("SEND", target, message.number)      # ghi sự kiện trước khi thông điệp rời đi
        self.sent += 1
        self.inboxes[target].put(message)

    def receive(self):
        message = self.inboxes[self.pid].get()          # chặn tới khi có thông điệp
        if message is None:
            self.finished_peers += 1
            return
        before = tuple(self.clock.vector)               # so sánh TRƯỚC khi trộn, trộn xong là mất dấu
        conflict = (before, message.vector) if concurrent(before, message.vector) else ()
        self.clock.receive(message.lamport, message.vector)
        self._emit("RECV", message.sender, message.number, conflict)

    def _emit(self, kind, peer=-1, number=-1, conflict=()):
        lamport, vector = self.clock.stamp()
        self.output.put(Event(kind, self.pid, lamport, tuple(vector), peer, number, conflict))


def simulate(scripts=None, events=0, seed=None, on_event=None, pace=0.01):
    """Chạy 3 thread, thread gọi hàm này đóng vai Sink. Trả về danh sách sự kiện."""
    inboxes, output = [queue.Queue() for _ in range(N)], queue.Queue()
    processes = [Process(i, inboxes, output, scripts[i] if scripts else None, events, seed, pace)
                 for i in range(N)]
    for process in processes:
        process.start()
    collected, running = [], N
    while running:
        event = output.get()
        if event is None:
            running -= 1
            continue
        collected.append(event)
        if on_event:
            on_event(event)
    for process in processes:
        process.join()
    return collected
