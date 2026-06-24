import fitz
import os

import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\4 pages.pdf"
    if not os.path.exists(path):
        print("File does not exist!")
        return
        
    doc = fitz.open(path)
    print(f"Total pages: {len(doc)}")
    
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        print(f"\n================= PAGE {page_idx} (width: {page.rect.width}, height: {page.rect.height}) =================")
        words = page.get_text("words")
        print(f"Total words: {len(words)}")
        # Sort words top-to-bottom, then left-to-right
        words.sort(key=lambda w: (w[1], w[0]))
        
        # Let's print out the text line by line using simple grouping
        lines = {}
        for w in words:
            y = round(w[1], 1)
            found = False
            for gy in lines.keys():
                if abs(y - gy) < 4.0:
                    lines[gy].append(w)
                    found = True
                    break
            if not found:
                lines[y] = [w]
                
        for gy in sorted(lines.keys()):
            line_words = lines[gy]
            line_words.sort(key=lambda w: w[0])
            line_text = " ".join([w[4] for w in line_words])
            print(f"Y={gy:.1f}: {line_text}")
            
    doc.close()

if __name__ == '__main__':
    main()
