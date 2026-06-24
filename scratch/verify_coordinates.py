import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    doc = fitz.open(pdf_path)
    page = doc[0]
    words = page.get_text("words")
    
    print(f"Total words: {len(words)}")
    
    # Let's count how many match Travel Summary (classify_word_ts with page_idx=1)
    ts_words = []
    ws_words = []
    
    for w in words:
        x0, y0, x1, y1, text = w[0], w[1], w[2], w[3], w[4]
        text_lower = text.lower().strip()
        
        # Simple classification
        is_ts = False
        if any(k in text_lower for k in ['nov', '2024', '12:', '3:', '1\'00', '5:55', '8:21', '2:10']):
            is_ts = True
        elif '%' in text_lower or '47.5' in text_lower or '33.65' in text_lower:
            is_ts = False
        else:
            ws_keywords = ['fica', 'mica', 'retire', 'retirement', 'compensation', 'insurance', 'unemployment', 'health', 'life', 'benefits', 'vacation', 'holiday', 'sick', 'wage', 'wages', 'fringe', 'calculation', 'worksheet', 'regular', 'overtime', 'time', 'timo', 'tlmel', 'totti', 'security', 'worker', 'workers', 'leave']
            if any(k in text_lower for k in ws_keywords):
                is_ts = False
            elif text_lower in ['0', 'o', 'lo', 'io', 'id']:
                is_ts = False
            else:
                is_ts = True
                
        if is_ts:
            ts_words.append(w)
        else:
            ws_words.append(w)
            
    print(f"Classified TS words: {len(ts_words)}")
    print(f"Classified WS words: {len(ws_words)}")
    
    # Print some WS words
    print("\nSample WS words:")
    for w in ws_words[:20]:
        print(f"  ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) -> {w[4]}")
        
    doc.close()

if __name__ == '__main__':
    main()
