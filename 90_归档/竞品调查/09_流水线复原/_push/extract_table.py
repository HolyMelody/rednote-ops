import io, os, re
base = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(base, "..", "流水线复原.md")
out = os.path.join(base, "table.md")
lines = io.open(src, encoding="utf-8").read().split("\n")
start = None
for i, ln in enumerate(lines):
    if ln.startswith("| # | 步骤"):
        start = i
        break
rows = []
i = start
while i < len(lines) and lines[i].startswith("|"):
    rows.append(lines[i])
    i += 1
txt = "\n".join(rows) + "\n"
io.open(out, "w", encoding="utf-8").write(txt)
print("rows:", len(rows), "chars:", len(txt))
print(txt[:300])
