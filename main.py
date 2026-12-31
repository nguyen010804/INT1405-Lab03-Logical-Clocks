"""Mô phỏng đồng hồ logic: 3 thread P0, P1, P2 giao tiếp qua hàng đợi.

    python main.py                          kịch bản mẫu của đề, rồi chạy ngẫu nhiên
    python main.py --events 20 --seed 7     đổi số sự kiện và hạt giống ngẫu nhiên
    python main.py --log logs/trace.txt     đồng thời ghi trace ra file
"""
import argparse
import sys
import time

from analysis import analyse
from process import simulate

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Các bước sleep chỉ để dòng in ra đúng thứ tự trong đề. Giá trị đồng hồ không phụ thuộc chúng.
SAMPLE = [
    [("local",), ("send", 1)],                                      # P0
    [("recv",), ("sleep", 0.1), ("send", 2)],                       # P1
    [("sleep", 0.05), ("local",), ("sleep", 0.1), ("recv",)],       # P2
]
output_file = None


def say(text=""):
    print(text, flush=True)
    if output_file:
        output_file.write(text + "\n")


def show(event):
    action = {"LOCAL": "LOCAL EVENT", "SEND": f"SEND MSG to P{event.peer}",
              "RECV": f"RECV MSG fr P{event.peer}"}[event.kind]
    if event.conflict:
        mine, theirs = event.conflict
        say(f"[P{event.pid}] CONFLICT DETECTED with P{event.peer}! Vector {list(mine)} || {list(theirs)}")
    say(f"[P{event.pid}] {action:<15}| Lamport: {event.lamport:>2} | Vector: {list(event.vector)}")


def verify(events):
    r = analyse(events)
    conflicts = sum(bool(e.conflict) for e in events)
    say(f"[CHECK] {len(events)} sự kiện, {r['pairs']} cặp: {r['ordered']} có thứ tự nhân quả, {r['concurrent']} đồng thời")
    say(f"[CHECK] Conflict phát hiện khi nhận thông điệp: {conflicts}")
    say(f"[CHECK] Vector clock phân loại sai: {r['vector_errors']} cặp")
    say(f"[CHECK] Lamport vi phạm a -> b thì L(a) < L(b): {r['lamport_errors']} cặp")
    say(f"[CHECK] Lamport khác nhau dù hai sự kiện đồng thời: {r['lamport_misleading']} cặp "
        "(vì vậy L(a) < L(b) không chứng minh được a -> b)")
    ok = not r["vector_errors"] and not r["lamport_errors"]
    say(f"[CHECK] KẾT QUẢ: {'PASS' if ok else 'FAIL'}")
    return ok


def main():
    global output_file
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=int, default=6, help="số sự kiện ngẫu nhiên mỗi tiến trình tự sinh")
    parser.add_argument("--seed", type=int, default=1405)
    parser.add_argument("--log", help="ghi trace ra file")
    args = parser.parse_args()
    if args.events < 0:
        parser.error("--events phải >= 0")
    if args.log:
        output_file = open(args.log, "w", encoding="utf-8")

    say("=== PHẦN 1: kịch bản mẫu trong đề ===")
    results = [verify(simulate(SAMPLE, on_event=show))]
    say(f"\n=== PHẦN 2: sự kiện ngẫu nhiên (mỗi tiến trình {args.events}, seed {args.seed}) ===")
    results.append(verify(simulate(events=args.events, seed=args.seed, on_event=show)))
    say("\n=== PHẦN 3: chạy lặp để tìm lỗi (30 lượt, mỗi tiến trình 40 sự kiện) ===")
    start, bad, pairs = time.perf_counter(), 0, 0
    for seed in range(30):
        r = analyse(simulate(events=40, seed=seed, pace=0.0005))
        pairs += r["pairs"]
        bad += r["vector_errors"] + r["lamport_errors"]
    say(f"[CHECK] Đã đối chiếu {pairs} cặp sự kiện trong {time.perf_counter() - start:.1f}s, số lỗi: {bad}")
    results.append(bad == 0)
    say(f"\n=== TỔNG KẾT: {sum(results)}/{len(results)} phần đạt ===")
    raise SystemExit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
