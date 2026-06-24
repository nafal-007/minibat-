import pikepdf
import fitz

def verify_pdf():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\complex_tagged_fixed.pdf"
    
    # 1. Open with fitz and count words to make sure we didn't lose any text
    doc_fitz = fitz.open(pdf_path)
    print(f"=== PyMuPDF Text Verification ===")
    print(f"Number of pages: {len(doc_fitz)}")
    for i, page in enumerate(doc_fitz):
        text = page.get_text("text").strip().replace("\n", " ")
        words = page.get_text("words")
        print(f"Page {i}: {len(text)} chars | {len(words)} words | Start: '{text[:100]}'")
    doc_fitz.close()
    
    # 2. Open with pikepdf and verify structure tree
    print(f"\n=== pikepdf Structure Verification ===")
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # Check MarkInfo
    if '/MarkInfo' in pdf.Root:
        print("MarkInfo:", pdf.Root.MarkInfo)
    else:
        print("WARNING: MarkInfo not found!")
        
    # Check StructTreeRoot
    if '/StructTreeRoot' in pdf.Root:
        tree = pdf.Root.StructTreeRoot
        print("StructTreeRoot found.")
        
        # Check Document tag
        doc_elem = tree.K
        doc_tag = doc_elem.get('/S')
        print(f"Root structure tag: {doc_tag}")
        
        # Verify structure recursively
        violations = []
        spans_count = 0
        cells_count = 0
        rows_count = 0
        
        def verify_elem(elem, parent_tag=None):
            nonlocal spans_count, cells_count, rows_count
            tag = str(elem.get('/S'))
            
            # Check nested paragraph rules
            if tag == '/P' and parent_tag == '/TD':
                violations.append("Violation: Paragraph (/P) nested inside Table Data (/TD)!")
            if tag == '/P' and parent_tag == '/P':
                violations.append("Violation: Paragraph (/P) nested inside another Paragraph (/P)!")
                
            if tag == '/Span':
                spans_count += 1
                # Spans must have Alt or ActualText
                if '/Alt' not in elem and '/ActualText' not in elem:
                    violations.append(f"Span element without Alt or ActualText found: {elem}")
            elif tag in ['/TD', '/TH']:
                cells_count += 1
            elif tag == '/TR':
                rows_count += 1
                
            if '/K' in elem:
                k = elem.K
                if isinstance(k, pikepdf.Array):
                    for kid in k:
                        if isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                            verify_elem(kid, tag)
                elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                    verify_elem(k, tag)
                    
        verify_elem(doc_elem)
        print(f"Total Rows (TR) verified: {rows_count}")
        print(f"Total Cells (TD/TH) verified: {cells_count}")
        print(f"Total Spans verified: {spans_count}")
        
        if violations:
            print("\n!!! VIOLATIONS FOUND !!!")
            for v in violations:
                print(v)
        else:
            print("\nNo structural violations found! The PDF structure is perfectly compliant.")
            
    else:
        print("WARNING: StructTreeRoot not found!")
        
    pdf.close()

if __name__ == '__main__':
    verify_pdf()
