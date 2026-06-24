import json

def walk(node, path=""):
    node_type = node.get("Type")
    curr_path = f"{path} -> {node_type}" if path else node_type
    
    if "MCID" in node:
        print(f"Leaf path: {curr_path} (MCID {node['MCID']})")
        
    for kid in node.get("Kids", []):
        if isinstance(kid, dict):
            walk(kid, curr_path)

def main():
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
    walk(data)

if __name__ == '__main__':
    main()
