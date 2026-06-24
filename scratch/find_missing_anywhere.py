import json

def find_missing(node, path=""):
    if isinstance(node, dict):
        t = node.get("Type")
        if not t:
            print(f"Missing Type at path: {path} -> dict keys: {list(node.keys())}")
        for k, v in node.items():
            find_missing(v, f"{path} -> {k}")
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            find_missing(item, f"{path}[{idx}]")

def main():
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
    find_missing(data, "Root")

if __name__ == '__main__':
    main()
