import json
import re

def main():
    with open('sample_structure_perfect.json', encoding='utf-8') as f:
        data = json.load(f)
        
    candidates = []
    
    def walk(node):
        if 'MCID' in node and 'Words' in node:
            words = node['Words']
            if words:
                text = " ".join(w['Text'] for w in words).strip()
                # Remove extra spaces
                text = re.sub(r'\s+', ' ', text)
                candidates.append((node['Page'], node['MCID'], text))
        for k in node.get('Kids', []):
            if isinstance(k, dict):
                walk(k)
                
    walk(data)
    
    # Let's save candidates to a file
    with open('scratch/all_cell_texts.txt', 'w', encoding='utf-8') as out:
        for pg, mcid, text in candidates:
            out.write(f"Page {pg}, MCID {mcid}: {text!r}\n")
            
    print(f"Extracted {len(candidates)} text segments to scratch/all_cell_texts.txt")

if __name__ == '__main__':
    main()
