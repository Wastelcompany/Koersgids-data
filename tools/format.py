#!/usr/bin/env python3
"""Schrijft koersgids.json in vaste opmaak: een koers per blok, uitzendingen op een regel."""
import json, sys

path = sys.argv[1] if len(sys.argv) > 1 else "koersgids.json"
doc = json.load(open(path, encoding="utf-8"))
j = lambda x: json.dumps(x, ensure_ascii=False, separators=(", ", ": "))
out = ['{', f' "schema": {doc["schema"]},', f' "updated": {j(doc["updated"])},', f' "season": {j(doc.get("season", ""))},', ' "races": [']
blocks = []
for r in doc["races"]:
    lines = []
    for k, v in r.items():
        if k == "where":
            ws = ",\n".join("    " + j(w) for w in v)
            lines.append(f'  "where": [\n{ws}\n  ]')
        elif k == "starts":
            lines.append(f'  "starts": {j(v)}')
        else:
            lines.append(f'  {j(k)}: {j(v)}')
    blocks.append(" {\n" + ",\n".join(lines) + "\n }")
out.append(",\n".join(blocks))
out += [" ]", "}"]
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
