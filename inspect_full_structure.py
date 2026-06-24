"""
Inspect ALL element types in the structure tree of the OCR Stormwater PDF
to understand what types exist (P, TD, TH, Table, TR, Figure, etc.)
"""
import pikepdf
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    struct_root = pdf.Root["/StructTreeRoot"]
    doc_elem = struct_root["/K"]
    doc_k = doc_elem["/K"]
    
    print(f"Total structure elements: {len(doc_k)}")
    
    # Count element types, track page info
    type_counts = {}
    elem_details = []
    
    for i, elem in enumerate(doc_k):
        if not hasattr(elem, 'keys'):
            continue
        
        s_type = str(elem.get("/S", "?"))
        pg = elem.get("/Pg")
        page_idx = None
        if pg is not None:
            for pi, p in enumerate(pages):
                if p.objgen == pg.objgen:
                    page_idx = pi
                    break
        
        k = elem.get("/K")
        k_desc = "int" if isinstance(k, int) else (f"array({len(k)})" if hasattr(k, '__len__') else str(type(k).__name__))
        
        # Check for ActualText
        has_at = elem.get("/ActualText") is not None
        
        type_counts[s_type] = type_counts.get(s_type, 0) + 1
        
        if page_idx is not None and page_idx < 10:
            elem_details.append({
                "idx": i, "type": s_type, "page": page_idx,
                "k": k, "k_desc": k_desc, "has_at": has_at
            })
    
    print(f"\nElement type counts (all pages):")
    for t, c in sorted(type_counts.items()):
        print(f"  {t}: {c}")
    
    print(f"\nElements on pages 1-10: {len(elem_details)}")
    print(f"\nBreakdown on pages 1-10:")
    pg_type = {}
    for e in elem_details:
        key = (e["page"], e["type"])
        pg_type[key] = pg_type.get(key, 0) + 1
    for (pg, t), c in sorted(pg_type.items()):
        print(f"  Pg{pg+1} {t}: {c}")
    
    print(f"\nFirst 30 elements on pages 1-10 with details:")
    for e in elem_details[:30]:
        at_str = " [HAS_AT]" if e["has_at"] else ""
        print(f"  [{e['idx']}] Pg{e['page']+1} {e['type']} K={e['k_desc']}{at_str}")
    
    # Check the ParentTree structure
    pt = struct_root.get("/ParentTree")
    print(f"\nParentTree type: {type(pt)}")
    if pt is not None:
        print(f"ParentTree keys: {list(pt.keys()) if hasattr(pt, 'keys') else 'N/A'}")
        # ParentTree is a NumberTree with /Nums
        nums = pt.get("/Nums")
        if nums is not None:
            print(f"ParentTree /Nums length: {len(nums)}")
            print(f"First 10 entries (key,value): ")
            for i in range(0, min(20, len(nums)), 2):
                key = nums[i]
                val = nums[i+1]
                vtype = type(val).__name__
                vlen = len(val) if hasattr(val, '__len__') else "N/A"
                print(f"  [{key}] -> {vtype} len={vlen}")
        
        # Check StructParents for each page
        print(f"\nPage StructParents values:")
        for pi in range(min(10, len(pages))):
            sp = pages[pi].get("/StructParents")
            print(f"  Page {pi+1}: StructParents={sp}")
