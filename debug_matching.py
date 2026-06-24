import fitz
import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    input_path = r"__pycache__\last 6 pages.pdf"
    
    doc_fitz = fitz.open(input_path)
    page_fitz = doc_fitz[0]
    words = page_fitz.get_text("words")
    mat = page_fitz.rotation_matrix
    print("Page rotation:", page_fitz.rotation)
    print("Rotation matrix:", mat)
    
    pdf = pikepdf.Pdf.open(input_path)
    page_pdf = pdf.pages[0]
    cs = pikepdf.parse_content_stream(page_pdf)
    
    Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    leading = 0.0
    Tf_size = 1.0
    
    match_count = 0
    total_text_ops = 0
    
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
        elif op == "Tf":
            Tf_size = float(operands[1])
        elif op in ("Tj", "TJ", "'", "\""):
            if op == "TJ":
                for item in operands[0]:
                    if not isinstance(item, (str, bytes, pikepdf.String)):
                        w_val = float(item)
                        tx = - (w_val / 1000.0) * Tf_size
                        Tm[4] += tx * Tm[0]
                        Tm[5] += tx * Tm[1]
                    else:
                        total_text_ops += 1
                        pt_user = fitz.Point(Tm[4], Tm[5])
                        pt_fitz = pt_user * mat
                        x_swapped, y_swapped = pt_fitz.y, pt_fitz.x
                        
                        best_w = None
                        min_dist = float('inf')
                        for w in words:
                            d = (x_swapped - w[0])**2 + (y_swapped - w[3])**2
                            if d < min_dist:
                                min_dist = d
                                best_w = w
                                
                        if total_text_ops <= 50:
                            print(f"Sub-Op {total_text_ops}: Text={str(item)!r}")
                            print(f"  Tm: ({Tm[4]:.2f}, {Tm[5]:.2f}) | pt_fitz: ({pt_fitz.x:.2f}, {pt_fitz.y:.2f})")
                            if best_w:
                                print(f"  Matched: '{best_w[4]}' dist={min_dist:.2f} bbox=({best_w[0]:.2f}, {best_w[1]:.2f}, {best_w[2]:.2f}, {best_w[3]:.2f})")
                        
                        if min_dist < 20000.0:
                            match_count += 1
                            
                        # Shift Tm by string width (estimate)
                        # The font uses 2-byte encoding, so length / 2 is the number of glyphs
                        tx = (len(str(item)) / 2.0) * 0.55 * Tf_size
                        Tm[4] += tx * Tm[0]
                        Tm[5] += tx * Tm[1]
            else:
                total_text_ops += 1
                pt_user = fitz.Point(Tm[4], Tm[5])
                pt_fitz = pt_user * mat
                x_swapped, y_swapped = pt_fitz.y, pt_fitz.x
                
                best_w = None
                min_dist = float('inf')
                for w in words:
                    d = (x_swapped - w[0])**2 + (y_swapped - w[3])**2
                    if d < min_dist:
                        min_dist = d
                        best_w = w
                        
                if total_text_ops <= 50:
                    print(f"Op {total_text_ops}: {op} operands={operands}")
                    print(f"  Tm: ({Tm[4]:.2f}, {Tm[5]:.2f}) | pt_fitz: ({pt_fitz.x:.2f}, {pt_fitz.y:.2f})")
                    if best_w:
                        print(f"  Matched: '{best_w[4]}' dist={min_dist:.2f} bbox=({best_w[0]:.2f}, {best_w[1]:.2f}, {best_w[2]:.2f}, {best_w[3]:.2f})")
                
                if min_dist < 20000.0:
                    match_count += 1
                    
                # Shift Tm by string width (estimate)
                tx = (len(str(operands[0])) / 2.0) * 0.55 * Tf_size
                Tm[4] += tx * Tm[0]
                Tm[5] += tx * Tm[1]
                
    print(f"Total text ops: {total_text_ops}")
    print(f"Matches using swapped logic: {match_count}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
