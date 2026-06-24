import json

def find_dict_no_type(node, path=""):
    if isinstance(node, dict):
        # We only care about structure elements, which do not have the 'Text' key (word details)
        if "Text" not in node:
            t = node.get("Type")
            if not t:
                print(f"Structure element dict missing 'Type' at path: {path} -> keys: {list(node.keys())}")
        for k, v in node.items():
            if k == "Kids":
                if isinstance(v, list):
                    for idx, item in enumerate(v):
                        find_dict_no_type(item, f"{path}->Kids[{idx}]")
                else:
                    find_dict_no_type(v, f"{path}->Kids")

def main():
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
    find_dict_no_type(data, "Root")

if __name__ == '__main__':
    main()
