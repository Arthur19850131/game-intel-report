import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import analysis

snap = analysis.load_snapshot(Path(__file__).resolve().parent.parent / "data" / "2026-12-08.json")
free = snap["charts"]["free_games"][:50]

counts = {}
unknown = []
for r in free:
    label, _, note = analysis.classify(r["name"], r.get("genres", []))
    counts[label] = counts.get(label, 0) + 1
    if label.startswith("其他"):
        unknown.append((r["rank"], r["name"], r.get("genres")))

for k, v in sorted(counts.items(), key=lambda x: -x[1]):
    print(f"{v:>3}  {k}")
print("\n-- unclassified --")
for rank, name, genres in unknown:
    print(f"{rank:>3}  {name}  {genres}")
