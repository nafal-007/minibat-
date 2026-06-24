import json

def main():
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
        
    chars = set()
    
    def walk(node):
        for w in node.get("Words", []):
            for c in w["Text"]:
                if ord(c) > 127:
                    chars.add(c)
        for k in node.get("Kids", []):
            if isinstance(k, dict):
                walk(k)
                
    walk(data)
    with open('scratch/non_ascii_chars.txt', 'w', encoding='utf-8') as out:
        out.write("Unique non-ASCII characters:\n")
        for c in sorted(chars):
            out.write(f"Char: {c!r} (Unicode: {ord(c)}, Hex: {hex(ord(c))})\n")
    print("Non-ASCII characters written to scratch/non_ascii_chars.txt")

if __name__ == '__main__':
    main()
