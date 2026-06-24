import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        data = json.load(f)
        
    print("Keys in JSON root:", list(data.keys()))
    
    # We want to traverse and find all nodes on Page 1 (index 1)
    p1_nodes = []
    
    def traverse(node):
        if isinstance(node, dict):
            pg = node.get("Page", -1)
            if pg == 1:
                p1_nodes.append(node)
            for kid in node.get("Kids", []):
                traverse(kid)
                
    traverse(data)
    print(f"Total elements on Page 1: {len(p1_nodes)}")
    
    # Print the structure tree of elements on Page 1
    # We can print their types, MCIDs, and text or words
    def print_node_summary(node, indent=""):
        node_type = node.get("Type", "Unknown")
        mcid = node.get("MCID", "N/A")
        text = ""
        if "Words" in node:
            text = " ".join(w["Text"] for w in node["Words"])
        elif "Alt" in node:
            text = f"[Alt: {node['Alt']}]"
        
        print(f"{indent}- Type={node_type}, MCID={mcid}, Text={repr(text)}")
        for kid in node.get("Kids", []):
            if isinstance(kid, dict):
                print_node_summary(kid, indent + "  ")
            else:
                print(f"{indent}  - MCID={kid} (inline)")

    # Print root level kids of data that have page 1 elements
    for kid in data.get("Kids", []):
        # check if this kid or its descendants are on page 1
        has_p1 = False
        def check_p1(n):
            nonlocal has_p1
            if isinstance(n, dict):
                if n.get("Page", -1) == 1:
                    has_p1 = True
                for k in n.get("Kids", []):
                    check_p1(k)
        check_p1(kid)
        if has_p1:
            print("\n=== Root Kid containing Page 1 ===")
            print_node_summary(kid)

if __name__ == '__main__':
    main()
