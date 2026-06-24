"""
Verify the corrections applied to the output PDF.
Show which elements got ActualText and what the values are.
"""
import pikepdf
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7_spelled.pdf"

def decode_actual_text(at_bytes):
    if not at_bytes:
        return ""
    raw = bytes(at_bytes)
    if raw.startswith(b'\xfe\xff'):
        return raw[2:].decode('utf-16-be', errors='replace')
    try:
        return raw.decode('latin-1', errors='replace')
    except:
        return repr(raw)

with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    struct_root = pdf.Root["/StructTreeRoot"]
    doc_elem = struct_root["/K"]
    doc_k = doc_elem["/K"]
    
    print(f"Total structure elements: {len(doc_k)}")
    print(f"\nElements WITH /ActualText on pages 1-10:")
    print(f"{'='*70}")
    
    at_count = 0
    span_count = 0
    
    for elem in doc_k:
        if not hasattr(elem, 'keys'):
            continue
        
        pg = elem.get("/Pg")
        if pg is None:
            continue
        
        page_idx = None
        for pi, p in enumerate(pages):
            if p.objgen == pg.objgen:
                page_idx = pi
                break
        if page_idx is None or page_idx >= 10:
            continue
        
        s_type = str(elem.get("/S", "?"))
        at = elem.get("/ActualText")
        
        if at is not None:
            at_text = decode_actual_text(at)
            print(f"  Pg{page_idx+1} [{s_type}]: {repr(at_text[:70])}")
            at_count += 1
        
        # Check Span children
        k = elem.get("/K")
        if k is not None and not isinstance(k, int):
            try:
                for child in k:
                    if hasattr(child, 'keys'):
                        cs = str(child.get("/S", "?"))
                        child_at = child.get("/ActualText")
                        if child_at is not None:
                            cat_text = decode_actual_text(child_at)
                            print(f"    Pg{page_idx+1} [{s_type}>[{cs}]: {repr(cat_text[:60])}")
                            span_count += 1
            except TypeError:
                pass
    
    print(f"\n{'='*70}")
    print(f"Elements with ActualText: {at_count}")
    print(f"Span children with ActualText: {span_count}")
    print(f"Total: {at_count + span_count}")
