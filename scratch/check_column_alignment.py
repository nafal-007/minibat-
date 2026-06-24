import fitz
import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    doc = fitz.open(pdf_path)
    page = doc[0]
    words = page.get_text("words")
    
    col_bounds = [
        (0, 140),     # 0: Name
        (140, 220),   # 1: Position
        (220, 295),   # 2: Date
        (295, 325),   # 3: Reg Hours
        (325, 360),   # 4: O.T. Hours
        (360, 395),   # 5: VT1 Hours
        (395, 421),   # 6: VT2 Hours
        (421, 450),   # 7: Reg Rate
        (450, 485),   # 8: O.T. Rate
        (485, 522),   # 9: Rate O.T Hours
        (522, 534),   # 10: VT1 Rate
        (534, 550),   # 11: VT2 Rate
        (550, 585),   # 12: Reg Wages
        (585, 630),   # 13: Rate VT2 Hour*
        (630, 660),   # 14: VT2 Hours Benefit Rale
        (660, 720),   # 15: VT1 Wages
        (720, 760),   # 16: Overtime Wages
        (760, 805),   # 17: VT1 Time Wages
        (805, 838),   # 18: VT2 Wages
        (838, 880),   # 19: Reg Cost
        (880, 925),   # 20: O.T. Cost
        (925, 978),   # 21: VT1 Total Cost
        (978, 1024),  # 22: VT2 Total Cost
        (1024, 1150)  # 23: Total Cost
    ]
    
    def get_col_idx(x):
        for idx, (low, high) in enumerate(col_bounds):
            if low <= x < high:
                return idx
        return 23
        
    # Group words by lines
    lines = []
    for w in words:
        found = False
        for line in lines:
            line_y = sum(item[1] for item in line) / len(line)
            if abs(w[1] - line_y) < 3.5:
                line.append(w)
                found = True
                break
        if not found:
            lines.append([w])
            
    lines.sort(key=lambda l: sum(item[1] for item in l)/len(l))
    
    for l_idx, line in enumerate(lines):
        line.sort(key=lambda w: w[0])
        print(f"\nLine {l_idx}: Y_avg={sum(w[1] for w in line)/len(line):.2f}")
        for w in line:
            col = get_col_idx(w[0])
            print(f"  Col {col} ({w[0]:.1f} - {w[2]:.1f}) -> {repr(w[4])}")
            
    doc.close()

if __name__ == '__main__':
    main()
