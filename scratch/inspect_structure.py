import json
import sys

def walk_tree(node, out, depth=0):
    node_type = node.get("Type")
    colspan = node.get("ColSpan")
    rowspan = node.get("RowSpan")
    alt = node.get("Alt")
    mcid = node.get("MCID")
    words = node.get("Words", [])
    
    info = []
    if colspan is not None or rowspan is not None:
        info.append(f"Span(Col={colspan}, Row={rowspan})")
    if alt is not None:
        info.append(f"Alt={alt!r}")
    if mcid is not None:
        info.append(f"MCID={mcid}")
        if words:
            text = " ".join(w["Text"] for w in words)
            info.append(f"Text={text!r}")
            
    info_str = " ".join(info)
    prefix = "  " * depth
    if info_str:
        out.write(f"{prefix}{node_type}: {info_str}\n")
    else:
        out.write(f"{prefix}{node_type}\n")
        
    for kid in node.get("Kids", []):
        if isinstance(kid, dict):
            walk_tree(kid, out, depth + 1)
        elif isinstance(kid, int):
            out.write(f"{prefix}  MCID={kid}\n")

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
        
    with open('scratch/structure_tree_dump.txt', 'w', encoding='utf-8') as out:
        out.write("--- Top Level Kids ---\n")
        for idx, kid in enumerate(data.get("Kids", [])):
            out.write(f"\n[Kid {idx} - {kid.get('Type')}]\n")
            walk_tree(kid, out)

if __name__ == '__main__':
    main()
