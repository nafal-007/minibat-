import fitz
import pikepdf

def main():
    pdf_path = r"new pdf\59-60.pdf"
    
    # 1. Open with fitz
    doc = fitz.open(pdf_path)
    print(f"Total Pages: {len(doc)}")
    
    for p_idx in range(len(doc)):
        page = doc[p_idx]
        print(f"Page {p_idx}: rect={page.rect}, rotation={page.rotation}")
        words = page.get_text("words")
        print(f"  Word count: {len(words)}")
        if words:
            print(f"  First 20 words: {[w[4] for w in words[:20]]}")
            print(f"  Last 20 words: {[w[4] for w in words[-20:]]}")
            
    doc.close()
    
    # 2. Open with pikepdf to check resources & fonts
    pdf = pikepdf.Pdf.open(pdf_path)
    for p_idx in range(len(pdf.pages)):
        page = pdf.pages[p_idx]
        print(f"Page {p_idx} StructParents: {page.get('/StructParents')}")
        if '/Resources' in page:
            res = page.Resources
            if '/Font' in res:
                print(f"  Fonts defined on Page {p_idx}:")
                for f_name, f_obj in res.Font.items():
                    base_font = f_obj.get('/BaseFont', 'Unknown')
                    subtype = f_obj.get('/Subtype', 'Unknown')
                    encoding = f_obj.get('/Encoding', 'Unknown')
                    print(f"    {f_name}: {base_font} ({subtype}, encoding={encoding})")
    
    if '/StructTreeRoot' in pdf.Root:
        print("StructTreeRoot exists in PDF Root!")
    else:
        print("No StructTreeRoot in PDF Root.")
        
    pdf.close()

if __name__ == '__main__':
    main()
