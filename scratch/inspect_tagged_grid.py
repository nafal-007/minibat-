import pikepdf
import fitz
import sys

sys.stdout.reconfigure(encoding='utf-8')

def main():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
    
    # Open tagged PDF with fitz to extract words by MCID
    doc = fitz.open(pdf_path)
    page = doc[0]
    words = page.get_text("words")
    
    # Open tagged PDF with pikepdf to traverse structure
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # We will build a mapping of MCID -> text
    mcid_to_text = {}
    
    # Wait, how were the MCIDs assigned?
    # They correspond to the index in the word list (0 to 278).
    # Let's verify by checking the ParentTree and structure elements.
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    table_ref = doc_ref.K[0]
    rows = table_ref.K
    
    grid = [["" for _ in range(24)] for _ in range(32)]
    
    for r_idx, row in enumerate(rows):
        cells = row.K
        for c_idx, cell in enumerate(cells):
            # A cell can contain a Span or MCIDs directly
            # Let's extract ActualText if present on the cell or its child Span
            if '/ActualText' in cell:
                grid[r_idx][c_idx] = str(cell.ActualText)
            elif '/K' in cell:
                k = cell.K
                # If child is a Span StructElem
                if isinstance(k, pikepdf.Dictionary) and str(k.get('/S', '')) == '/Span':
                    if '/ActualText' in k:
                        grid[r_idx][c_idx] = str(k.ActualText)
                    else:
                        # extract text from Span's MCID kids
                        span_kids = k.K
                        txt_list = []
                        if isinstance(span_kids, pikepdf.Array):
                            for kid in span_kids:
                                mcid = int(kid)
                                txt_list.append(words[mcid][4])
                        else:
                            mcid = int(span_kids)
                            txt_list.append(words[mcid][4])
                        grid[r_idx][c_idx] = " ".join(txt_list)
                else:
                    # extract text from cell's MCID kids
                    txt_list = []
                    if isinstance(k, pikepdf.Array):
                        for kid in k:
                            if isinstance(kid, pikepdf.Integer):
                                mcid = int(kid)
                                txt_list.append(words[mcid][4])
                    elif isinstance(k, pikepdf.Integer):
                        mcid = int(k)
                        txt_list.append(words[mcid][4])
                    grid[r_idx][c_idx] = " ".join(txt_list)
                    
    with open("scratch/tagged_grid_output.txt", "w", encoding="utf-8") as f:
        for r_idx in range(32):
            f.write(f"Row {r_idx:02d}:\n")
            for c_idx in range(24):
                val = grid[r_idx][c_idx].strip()
                if val:
                    f.write(f"  Col {c_idx:02d}: {repr(val)}\n")
                else:
                    f.write(f"  Col {c_idx:02d}: [Empty]\n")
                    
    print("Successfully generated tagged grid output in scratch/tagged_grid_output.txt")
    
    doc.close()
    pdf.close()

if __name__ == '__main__':
    main()
