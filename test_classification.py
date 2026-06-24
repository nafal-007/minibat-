import fitz
import sys

# Column index helpers
def get_col_idx_p0(y):
    if y >= 600.0: return 0
    elif 500.0 <= y < 600.0: return 1
    elif 380.0 <= y < 500.0: return 2
    elif 260.0 <= y < 380.0: return 3
    elif 120.0 <= y < 260.0: return 4
    else: return 5

def get_col_idx_p1_t1(y):
    if y >= 500.0: return 0
    elif 400.0 <= y < 500.0: return 1
    elif 300.0 <= y < 400.0: return 2
    elif 180.0 <= y < 300.0: return 3
    else: return 4

def get_col_idx_p1_t2(y):
    if y >= 500.0: return 0
    else: return 1

def get_col_idx_p2(y):
    if y >= 600.0: return 0
    elif 430.0 <= y < 600.0: return 1
    elif 300.0 <= y < 430.0: return 2
    elif 150.0 <= y < 300.0: return 3
    else: return 4

def get_col_idx_p3(y):
    if y >= 660.0: return 0
    elif 580.0 <= y < 660.0: return 1
    elif 520.0 <= y < 580.0: return 2
    elif 450.0 <= y < 520.0: return 3
    elif 380.0 <= y < 450.0: return 4
    elif 310.0 <= y < 380.0: return 5
    elif 240.0 <= y < 310.0: return 6
    elif 170.0 <= y < 240.0: return 7
    elif 100.0 <= y < 170.0: return 8
    else: return 9

def get_col_idx_p4(y):
    if y >= 500.0: return 0
    elif 380.0 <= y < 500.0: return 1
    else: return 2

def get_col_idx_p5(y):
    if y >= 600.0: return 0
    elif 500.0 <= y < 600.0: return 1
    elif 430.0 <= y < 500.0: return 2
    elif 320.0 <= y < 430.0: return 3
    elif 260.0 <= y < 320.0: return 4
    elif 200.0 <= y < 260.0: return 5
    elif 130.0 <= y < 200.0: return 6
    else: return 7

def group_words_to_rows(words, tolerance=5.0):
    rows = []
    for w in words:
        added = False
        for r in rows:
            avg_x = sum(item[0] for item in r) / len(r)
            if abs(w[0] - avg_x) < tolerance:
                r.append(w)
                added = True
                break
        if not added:
            rows.append([w])
    rows.sort(key=lambda r: sum(item[0] for item in r) / len(r))
    return rows

def test_page(p_idx, page):
    print(f"\n--- Page {p_idx} ---")
    words = page.get_text("words")
    
    # Classify words
    title_words = []
    t1_words = []
    t2_words = []
    t3_words = []
    f_words = []
    artifact_words = []
    
    for w in words:
        x = w[0]
        y = w[1]
        
        # Artifact check for page number (always bottom of page)
        if x >= 580.0:
            artifact_words.append(w)
            continue
            
        if p_idx == 0:
            if x < 110.0:
                title_words.append(w)
            elif 110.0 <= x < 260.0:
                t1_words.append(w)
            elif 260.0 <= x < 370.0:
                t2_words.append(w)
            elif 500.0 <= x < 583.0:
                f_words.append(w)
            else:
                artifact_words.append(w)
                
        elif p_idx == 1:
            if x < 100.0:
                title_words.append(w)
            elif 110.0 <= x < 185.0:
                t1_words.append(w)
            elif 185.0 <= x < 265.0:
                t2_words.append(w)
            elif 265.0 <= x < 360.0:
                t3_words.append(w)
            elif 360.0 <= x < 550.0:
                artifact_words.append(w)
            elif 550.0 <= x < 583.0:
                f_words.append(w)
            else:
                artifact_words.append(w)
                
        elif p_idx == 2:
            if x < 130.0:
                title_words.append(w)
            elif 130.0 <= x < 350.0:
                t1_words.append(w)
            elif 350.0 <= x < 550.0:
                artifact_words.append(w)
            elif 550.0 <= x < 583.0:
                f_words.append(w)
            else:
                artifact_words.append(w)
                
        elif p_idx == 3:
            if x < 110.0:
                title_words.append(w)
            elif 110.0 <= x < 320.0:
                t1_words.append(w)
            elif 320.0 <= x < 550.0:
                artifact_words.append(w)
            elif 550.0 <= x < 583.0:
                f_words.append(w)
            else:
                artifact_words.append(w)
                
        elif p_idx == 4:
            if y < 345.0:
                artifact_words.append(w)
            elif x < 120.0:
                title_words.append(w)
            elif 120.0 <= x < 350.0:
                t1_words.append(w)
            elif 350.0 <= x < 570.0:
                t2_words.append(w)
            else:
                artifact_words.append(w)
                
        elif p_idx == 5:
            if x < 115.0:
                title_words.append(w)
            elif 115.0 <= x < 400.0:
                t1_words.append(w)
            elif 400.0 <= x < 550.0:
                artifact_words.append(w)
            elif 550.0 <= x < 583.0:
                f_words.append(w)
            else:
                artifact_words.append(w)

    print(f"Title words: {len(title_words)}")
    print(f"Artifact words: {len(artifact_words)}")
    
    # Process T1
    if t1_words:
        t1_rows = group_words_to_rows(t1_words)
        print(f"Table 1: grouped into {len(t1_rows)} rows:")
        for r_idx, r in enumerate(t1_rows):
            r.sort(key=lambda item: item[1], reverse=True)
            txt = " | ".join(item[4] for item in r)
            print(f"  Row {r_idx} (avg X={sum(item[0] for item in r)/len(r):.2f}): {txt}")
            
    # Process T2
    if t2_words:
        t2_rows = group_words_to_rows(t2_words)
        print(f"Table 2: grouped into {len(t2_rows)} rows:")
        for r_idx, r in enumerate(t2_rows):
            r.sort(key=lambda item: item[1], reverse=True)
            txt = " | ".join(item[4] for item in r)
            print(f"  Row {r_idx} (avg X={sum(item[0] for item in r)/len(r):.2f}): {txt}")
            
    # Process T3
    if t3_words:
        t3_rows = group_words_to_rows(t3_words)
        print(f"Table 3: grouped into {len(t3_rows)} rows:")
        for r_idx, r in enumerate(t3_rows):
            r.sort(key=lambda item: item[1], reverse=True)
            txt = " | ".join(item[4] for item in r)
            print(f"  Row {r_idx} (avg X={sum(item[0] for item in r)/len(r):.2f}): {txt}")
            
    # Process Footnotes
    if f_words:
        f_paras = group_words_to_rows(f_words)
        print(f"Footnotes: grouped into {len(f_paras)} paragraphs:")
        for p_idx_f, p in enumerate(f_paras):
            p.sort(key=lambda item: item[1], reverse=True)
            txt = " ".join(item[4] for item in p)
            print(f"  P {p_idx_f}: {txt}")

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    doc = fitz.open(r"__pycache__\last 6 pages.pdf")
    for i in range(len(doc)):
        test_page(i, doc[i])
    doc.close()

if __name__ == '__main__':
    main()
