import json

def group_words():
    with open("sample_structure_perfect.json", encoding="utf-8") as f:
        data = json.load(f)
        
    all_words = []
    def collect_words(node):
        if isinstance(node, dict):
            if "Words" in node:
                for w in node["Words"]:
                    all_words.append({
                        "Text": w["Text"],
                        "X": w["X"],
                        "Y": w["Y"],
                        "W": w["W"],
                        "H": w["H"],
                        "Page": node["Page"]
                    })
            for kid in node.get("Kids", []):
                collect_words(kid)
                
    collect_words(data)
    
    with open("scratch/group_out.txt", "w", encoding="utf-8") as out:
        for pg in (0, 1):
            out.write(f"\n=== PAGE {pg} ===\n")
            pg_words = [w for w in all_words if w["Page"] == pg]
            pg_words.sort(key=lambda w: w["Y"])
            
            rows = []
            for w in pg_words:
                added = False
                for r in rows:
                    if abs(w["Y"] - r["Y_avg"]) < 5:
                        r["Words"].append(w)
                        r["Y_avg"] = sum(x["Y"] for x in r["Words"]) / len(r["Words"])
                        added = True
                        break
                if not added:
                    rows.append({
                        "Y_avg": w["Y"],
                        "Words": [w]
                    })
                    
            rows.sort(key=lambda r: r["Y_avg"])
            
            out.write(f"Grouped into {len(rows)} rows:\n")
            for idx, r in enumerate(rows):
                r["Words"].sort(key=lambda w: w["X"])
                row_text = " | ".join(f"[{w['X']:.1f}]: {w['Text']}" for w in r["Words"])
                out.write(f"  Row {idx} (Y={r['Y_avg']:.1f}): {row_text}\n")


if __name__ == "__main__":
    group_words()
