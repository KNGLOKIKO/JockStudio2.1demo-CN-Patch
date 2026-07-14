# -*- coding: utf-8 -*-
import json, os

batches_dir = "_batches"
total_done = 0
total_all = 0
pending = []

for i in range(1, 42):
    fn = f"batch_{i:02d}.json"
    path = os.path.join(batches_dir, fn)
    if not os.path.exists(path):
        print(f"{fn}: NOT FOUND")
        continue
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    done = sum(1 for v in data.values() if v)
    total = len(data)
    total_done += done
    total_all += total
    status = "OK" if done == total else "PENDING"
    print(f"{fn}: {done}/{total}  [{status}]")
    if done < total:
        pending.append(fn)

print()
print(f"Total: {total_done}/{total_all} ({100*total_done/total_all:.1f}%)")
print(f"Pending batches: {pending}")
