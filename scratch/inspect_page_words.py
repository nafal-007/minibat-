import json
import sys

def main():
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\4_pages_layout.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\inspect_page_words.txt", "w", encoding="utf-8") as out:
        for p in data:
            p_idx = p["page_idx"]
            out.write(f"\n================ PAGE {p_idx} WORDS ==================\n")
            words = p["words"]
            lines = []
            for w in words:
                found = False
                for line in lines:
                    if abs(w["y0"] - line[0]["y0"]) < 5.0:
                        line.append(w)
                        found = True
                        break
                if not found:
                    lines.append([w])
                    
            lines.sort(key=lambda line: line[0]["y0"])
            for line in lines:
                line.sort(key=lambda w: w["x0"])
                line_str = " | ".join([f"{w['text']}({w['x0']:.1f},{w['y0']:.1f})" for w in line])
                out.write(line_str + "\n")

if __name__ == '__main__':
    main()
