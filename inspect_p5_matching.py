import fitz
import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    input_path = r"__pycache__\last 6 pages.pdf"
    doc_fitz = fitz.open(input_path)
    page_fitz = doc_fitz[5]
    words = page_fitz.get_text("words")
    mat = page_fitz.rotation_matrix
    
    # Same line grouping as tag_last6_pdf.py
    lines = []
    for w in words:
        added = False
        for line in lines:
            if abs(w[0] - line[0][0]) < 1.0:
                line.append(w)
                added = True
                break
        if not added:
            lines.append([w])
    lines.sort(key=lambda line: line[0][0])
    
    word_line_map = {}
    for line_idx, line in enumerate(lines):
        for w in line:
            word_line_map[w] = line_idx
            
    # Same get_word_target_for_page mapping
    from tag_last6_pdf import get_word_target_for_page
    
    pdf = pikepdf.Pdf.open(input_path)
    page_pdf = pdf.pages[5]
    cs = pikepdf.parse_content_stream(page_pdf)
    
    Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    leading = 0.0
    
    mcid = 0
    for inst in cs:
        op = str(inst[1])
        operands = inst[0]
        
        if op == "BT":
            Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
            Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
            leading = 0.0
        elif op == "Tm":
            Tm = [float(x) for x in operands]
            Tlm = list(Tm)
        elif op == "Td":
            tx, ty = float(operands[0]), float(operands[1])
            new_e = tx * Tlm[0] + ty * Tlm[2] + Tlm[4]
            new_f = tx * Tlm[1] + ty * Tlm[3] + Tlm[5]
            Tlm[4] = new_e
            Tlm[5] = new_f
            Tm = list(Tlm)
        elif op == "TD":
            tx, ty = float(operands[0]), float(operands[1])
            leading = -ty
            new_e = tx * Tlm[0] + ty * Tlm[2] + Tlm[4]
            new_f = tx * Tlm[1] + ty * Tlm[3] + Tlm[5]
            Tlm[4] = new_e
            Tlm[5] = new_f
            Tm = list(Tlm)
        elif op == "T*":
            tx, ty = 0.0, -leading
            new_e = tx * Tlm[0] + ty * Tlm[2] + Tlm[4]
            new_f = tx * Tlm[1] + ty * Tlm[3] + Tlm[5]
            Tlm[4] = new_e
            Tlm[5] = new_f
            Tm = list(Tlm)
        elif op in ("Tj", "TJ", "'", "\""):
            pt_user = fitz.Point(Tm[4], Tm[5])
            pt_fitz = pt_user * mat
            x_fitz, y_fitz = pt_fitz.y, pt_fitz.x
            
            best_w = None
            min_dist = float('inf')
            for w in words:
                dist = (x_fitz - w[0])**2 + (y_fitz - w[3])**2
                if dist < min_dist:
                    min_dist = dist
                    best_w = w
                    
            if best_w is not None and min_dist < 1000.0:
                line_idx = word_line_map[best_w]
                target_type, target_key = get_word_target_for_page(5, line_idx, best_w[1])
                print(f"MCID {mcid}: Text={best_w[4]!r} (y={best_w[1]:.2f}, line={line_idx}) -> Target={target_type} {target_key} (dist={min_dist:.1f})")
                mcid += 1
            else:
                print(f"OP {op}: No close word matched! pt_fitz=({pt_fitz.x:.2f}, {pt_fitz.y:.2f}) operands={operands}")
                
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
