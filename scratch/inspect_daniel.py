import json
import sys

def walk_and_print(node, out, indent=0):
    node_type = node.get("Type")
    colspan = node.get("ColSpan")
    rowspan = node.get("RowSpan")
    mcid = node.get("MCID")
    words = node.get("Words", [])
    
    prefix = "  " * indent
    cell_info = ""
    if colspan: cell_info += f" ColSpan={colspan}"
    if rowspan: cell_info += f" RowSpan={rowspan}"
    
    if mcid is not None:
        text = " ".join(w["Text"] for w in words)
        out.write(f"{prefix}{node_type}{cell_info} (MCID {mcid}): {text!r}\n")
    else:
        out.write(f"{prefix}{node_type}{cell_info}\n")
        for k in node.get("Kids", []):
            if isinstance(k, dict):
                walk_and_print(k, out, indent + 1)
            elif isinstance(k, int):
                out.write(f"{prefix}  MCID={k}\n")

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
    with open('scratch/daniel_structure.txt', 'w', encoding='utf-8') as out:
        out.write("--- Daniel Machin (Table 1 / Kid 2) ---\n")
        walk_and_print(data['Kids'][2], out)
    print("Structure written to scratch/daniel_structure.txt")

if __name__ == '__main__':
    main()
