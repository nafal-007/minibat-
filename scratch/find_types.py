import json

def main():
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
        
    types = set()
    missing_type_nodes = []
    
    def walk(node):
        t = node.get("Type")
        if not t:
            missing_type_nodes.append(node)
        else:
            types.add(t)
        for k in node.get("Kids", []):
            if isinstance(k, dict):
                walk(k)
                
    walk(data)
    print("Unique types:", sorted(list(types)))
    print("Number of nodes with missing or empty type:", len(missing_type_nodes))
    if missing_type_nodes:
        print("Sample missing type nodes:", missing_type_nodes[:5])

if __name__ == '__main__':
    main()
