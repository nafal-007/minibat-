"""
CORRECT APPROACH: Add /Span + /ActualText to OCR Stormwater PDF (pages 1-10).

For each /P element on pages 1-10 with a misspelled text:
  CASE 1: /P has /K = integer (single MCID)
    -> Wrap: /P /K = [/Span {/K=mcid, /ActualText="correct", /P=P_ref}]
    -> Update ParentTree: ParentTree[page.StructParents][mcid] = Span_ref (was P_ref)
  
  CASE 2: /P has /K = array (already has Span/children)
    -> For each Span child, update its /ActualText if its text is wrong

RULES:
- Only pages 1-10
- Never change existing tags (no deletion, no restructuring beyond wrapping)
- Only add /Span where text is misspelled vs compelx_corrected.txt
"""
import pikepdf
import fitz
import re
import difflib
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

pdf_input  = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
corrected_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\compelx_corrected.txt"
pdf_output = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7_span_corrected.pdf"

# ── Parse corrected text (pages 1-10) ─────────────────────────────────────────
def parse_corrected_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    pages = {}
    parts = re.split(r'===\s*PAGE\s+(\d+)\s*===', content)
    for i in range(1, len(parts), 2):
        pn = int(parts[i])
        pages[pn] = parts[i+1].strip()
    return pages

corrected_pages = parse_corrected_text(corrected_path)

# Build flat list of corrected lines (pages 1-10 only)
all_corrected_lines = []
for pn in sorted(corrected_pages.keys()):
    if pn > 10:
        continue
    for line in corrected_pages[pn].split('\n'):
        s = line.strip()
        if s:
            all_corrected_lines.append(s)
print(f"Corrected lines loaded: {len(all_corrected_lines)}")

# ── Content stream helpers ────────────────────────────────────────────────────
def get_decoded_page_bytes(page_obj):
    contents = page_obj.get("/Contents")
    if contents is None:
        return b""
    if isinstance(contents, pikepdf.Array):
        return b"".join(c.read_bytes() for c in contents)
    return contents.read_bytes()

def get_mcid_position(stream_text, mcid):
    """Return (tx, ty) of a MCID block in content stream."""
    pat = rf'(?:/\w+\s+)?<<[^>]*?/MCID\s+{mcid}[^>]*?>>\s*BDC(.*?)EMC'
    m = re.search(pat, stream_text, re.DOTALL)
    if not m:
        return None
    block = m.group(1)
    tms = list(re.finditer(
        r'([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+Tm',
        block))
    if not tms:
        return None
    last = tms[-1]
    return float(last.group(5)), float(last.group(6))

def get_text_near(fitz_page, tx, ty, radius=20):
    """Get OCR text near PDF coordinate (tx, ty)."""
    h = fitz_page.rect.height
    fy = h - ty
    rect = fitz.Rect(tx - radius, fy - radius, tx + 400, fy + radius)
    words = fitz_page.get_text("words", clip=rect)
    if not words:
        rect2 = fitz.Rect(0, fy - 15, fitz_page.rect.width, fy + 15)
        words = fitz_page.get_text("words", clip=rect2)
    return ' '.join(w[4] for w in words)

# ── Text comparison helpers ────────────────────────────────────────────────────
def clean(t):
    return ' '.join(t.split()).strip() if t else ""

def find_best_match(ocr_text, threshold=0.55):
    """Find best corrected line matching OCR text."""
    if not ocr_text or len(clean(ocr_text)) < 3:
        return None, 0.0
    ocr_c = clean(ocr_text).lower()
    best, best_s = None, 0.0
    for line in all_corrected_lines:
        lc = clean(line).lower()
        if not lc:
            continue
        s = difflib.SequenceMatcher(None, ocr_c, lc).ratio()
        if s > best_s:
            best_s, best = s, line
    return (best, best_s) if best_s >= threshold else (None, best_s)

def meaningfully_differs(ocr, correct):
    a, b = clean(ocr).lower(), clean(correct).lower()
    if a == b:
        return False
    return difflib.SequenceMatcher(None, a, b).ratio() < 0.98

def safe_print(label, text):
    try:
        print(f"    {label}: {repr(text[:70])}")
    except Exception:
        print(f"    {label}: [unprintable]")

# ── ParentTree helpers ─────────────────────────────────────────────────────────
def build_parent_tree_map(struct_root):
    """
    Build a mapping: struct_parents_key -> list of (mcid_index, obj_ref) 
    from the ParentTree NumberTree.
    Returns: pt_nums (the /Nums array), and a dict {key: [obj_refs_array]}
    """
    pt = struct_root["/ParentTree"]
    nums = pt["/Nums"]
    # nums is [key0, val0, key1, val1, ...]
    result = {}
    for i in range(0, len(nums), 2):
        key = int(nums[i])
        val = nums[i+1]
        result[key] = val  # val is an array of object references
    return nums, result

def update_parent_tree(pt_map, struct_parents_key, mcid, new_ref):
    """
    Update ParentTree so that:
      pt_map[struct_parents_key][mcid] = new_ref
    """
    if struct_parents_key not in pt_map:
        return False
    arr = pt_map[struct_parents_key]
    if mcid >= len(arr):
        return False
    arr[mcid] = new_ref
    return True

# ── Main processing ───────────────────────────────────────────────────────────
print("Opening PDF files...")
fitz_doc = fitz.open(pdf_input)

stats = {"span_added": 0, "span_at_updated": 0, "skipped": 0, "no_match": 0, "no_diff": 0}

with pikepdf.open(pdf_input) as pdf:
    pages = list(pdf.pages)
    struct_root = pdf.Root["/StructTreeRoot"]
    doc_elem    = struct_root["/K"]   # Document element
    doc_k       = doc_elem["/K"]      # Array of all structure elements
    
    print(f"Total structure elements: {len(doc_k)}")
    
    # Build ParentTree map
    pt_nums, pt_map = build_parent_tree_map(struct_root)
    print(f"ParentTree entries: {len(pt_map)}")
    
    # Page StructParents values
    page_struct_parents = {}
    for pi, page in enumerate(pages):
        sp = page.get("/StructParents")
        if sp is not None:
            page_struct_parents[pi] = int(sp)
    print(f"Page StructParents: {page_struct_parents}")
    
    # Pre-decode page content streams  
    page_stream_cache = {}
    for pi in range(min(10, len(pages))):
        raw = get_decoded_page_bytes(pages[pi])
        page_stream_cache[pi] = raw.decode('latin-1', errors='replace')
    
    # Process all elements on pages 1-10
    for elem_idx, elem in enumerate(doc_k):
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
        
        s_type   = str(elem.get("/S", "?"))
        fitz_pg  = fitz_doc[page_idx]
        stream   = page_stream_cache[page_idx]
        sp_key   = page_struct_parents.get(page_idx)
        k_val    = elem.get("/K")
        
        # ── CASE 1: /P with single integer MCID ───────────────────────────────
        if isinstance(k_val, int):
            mcid = k_val
            pos = get_mcid_position(stream, mcid)
            if pos is None:
                stats["skipped"] += 1
                continue
            tx, ty = pos
            ocr_text = get_text_near(fitz_pg, tx, ty)
            if not ocr_text.strip():
                stats["skipped"] += 1
                continue
            
            best_match, score = find_best_match(ocr_text)
            if best_match is None:
                stats["no_match"] += 1
                continue
            if not meaningfully_differs(ocr_text, best_match):
                stats["no_diff"] += 1
                continue
            
            print(f"  Pg{page_idx+1} [{s_type}] MCID={mcid} (score={score:.2f}) -> ADDING SPAN")
            safe_print("OCR", ocr_text)
            safe_print("COR", best_match)
            
            # Get elem's own object reference (for /P field of child Span)
            # elem is an indirect object in pikepdf
            elem_ref = elem  # will use directly as parent ref
            
            # Create the /Span child as a new indirect object
            span_dict = pikepdf.Dictionary(
                S=pikepdf.Name("/Span"),
                K=pikepdf.Integer(mcid),
                P=elem,          # Parent = the /P element
                Pg=elem["/Pg"],  # Same page
                ActualText=pikepdf.String(best_match)
            )
            span_obj = pdf.make_indirect(span_dict)
            
            # Update the /P element: K changes from int to array containing Span
            elem["/K"] = pikepdf.Array([span_obj])
            
            # Update ParentTree: ParentTree[sp_key][mcid] = span_obj
            if sp_key is not None:
                updated = update_parent_tree(pt_map, sp_key, mcid, span_obj)
                if not updated:
                    print(f"    WARNING: Could not update ParentTree[{sp_key}][{mcid}]")
            
            stats["span_added"] += 1
        
        # ── CASE 2: /P with array K (has existing Span children) ──────────────
        elif k_val is not None:
            try:
                children = list(k_val)
                for child in children:
                    if not hasattr(child, 'keys'):
                        # Bare MCID in array
                        if isinstance(child, int):
                            mcid = child
                            pos = get_mcid_position(stream, mcid)
                            if pos is None:
                                continue
                            tx, ty = pos
                            ocr_text = get_text_near(fitz_pg, tx, ty)
                            best_match, score = find_best_match(ocr_text)
                            if best_match and meaningfully_differs(ocr_text, best_match):
                                # This bare MCID needs a Span wrapper
                                # Create Span
                                span_dict = pikepdf.Dictionary(
                                    S=pikepdf.Name("/Span"),
                                    K=pikepdf.Integer(mcid),
                                    P=elem,
                                    Pg=elem["/Pg"],
                                    ActualText=pikepdf.String(best_match)
                                )
                                span_obj = pdf.make_indirect(span_dict)
                                # Find and replace the bare int in k_val
                                for j in range(len(k_val)):
                                    try:
                                        if int(k_val[j]) == mcid:
                                            k_val[j] = span_obj
                                            break
                                    except Exception:
                                        pass
                                if sp_key is not None:
                                    update_parent_tree(pt_map, sp_key, mcid, span_obj)
                                stats["span_added"] += 1
                                print(f"  Pg{page_idx+1} [{s_type}] MCID={mcid} bare->Span (score={score:.2f})")
                        continue
                    
                    # Child is a dict (Span element)
                    child_s = str(child.get("/S", "?"))
                    child_k = child.get("/K")
                    if child_k is None:
                        continue
                    
                    try:
                        mcid = int(child_k)
                    except (TypeError, ValueError):
                        continue
                    
                    pos = get_mcid_position(stream, mcid)
                    if pos is None:
                        continue
                    tx, ty = pos
                    ocr_text = get_text_near(fitz_pg, tx, ty)
                    if not ocr_text.strip():
                        continue
                    
                    best_match, score = find_best_match(ocr_text)
                    if best_match is None:
                        continue
                    if not meaningfully_differs(ocr_text, best_match):
                        continue
                    
                    # Update or add ActualText on this Span
                    print(f"  Pg{page_idx+1} [{s_type}>[{child_s}]] MCID={mcid} (score={score:.2f}) -> SPAN ActualText")
                    safe_print("OCR", ocr_text)
                    safe_print("COR", best_match)
                    child["/ActualText"] = pikepdf.String(best_match)
                    stats["span_at_updated"] += 1
            
            except (TypeError, Exception) as e:
                print(f"  ERROR processing array K at idx {elem_idx}: {e}")
    
    fitz_doc.close()
    
    print(f"\n{'='*65}")
    print(f"NEW /Span elements added (wrapped single MCID):  {stats['span_added']}")
    print(f"Existing /Span ActualText updated:               {stats['span_at_updated']}")
    print(f"No corrected match found:                        {stats['no_match']}")
    print(f"Text already correct (no diff):                  {stats['no_diff']}")
    print(f"Skipped (no position/text):                      {stats['skipped']}")
    print(f"{'='*65}")
    
    total = stats['span_added'] + stats['span_at_updated']
    if total > 0:
        print(f"\nSaving to: {pdf_output}")
        pdf.save(pdf_output)
        print("Saved successfully!")
    else:
        print("\nNo changes to save.")

print("\nDone!")
