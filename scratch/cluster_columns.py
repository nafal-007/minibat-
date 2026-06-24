import json

def cluster_columns():
    with open("sample_structure_perfect.json", encoding="utf-8") as f:
        data = json.load(f)
        
    all_cells = []
    
    def collect_cells(node):
        if isinstance(node, dict):
            if node.get("Type") in ("TH", "TD"):
                words = []
                def get_words(n):
                    if isinstance(n, dict):
                        if "Words" in n:
                            words.extend(n["Words"])
                        for k in n.get("Kids", []):
                            get_words(k)
                get_words(node)
                if words:
                    min_x = min(w["X"] for w in words)
                    max_x = max(w["X"] + w["W"] for w in words)
                    text = " ".join(w["Text"] for w in words).strip()
                    all_cells.append((min_x, max_x, text))
            for kid in node.get("Kids", []):
                collect_cells(kid)
                
    collect_cells(data)
    # Sort cells by min_x
    all_cells.sort(key=lambda x: x[0])
    with open("scratch/cluster_out.txt", "w", encoding="utf-8") as out:
        out.write(f"Total cells with words: {len(all_cells)}\n")

        for cell in all_cells:
            out.write(f"X=[{cell[0]:.2f}, {cell[1]:.2f}] Text='{cell[2]}'\n")


if __name__ == "__main__":
    cluster_columns()
