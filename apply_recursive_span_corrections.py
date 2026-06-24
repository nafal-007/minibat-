"""
Apply recursive spelling corrections to OCR Stormwater PDF (pages 1-10).
For all structure elements (P, TD, TH, Span, L, H2, etc.) resolved to pages 1-10:
- Precomputes MCID texts using x-interval word grouping to avoid column mixing.
- Traverses structure tree recursively.
- If text is incorrect vs compelx_corrected.txt:
  - If element is already a /Span: update/add /ActualText.
  - If element has /K as single integer MCID or array of integers: wrap in /Span child and update ParentTree.
"""
import pikepdf
import fitz
import re
import difflib
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

pdf_input = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
corrected_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\compelx_corrected.txt"
pdf_output = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7_span_corrected.pdf"

# ── Parse corrected text (pages 1-10) ─────────────────────────────────────────
def parse_corrected_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    pages_dict = {}
    parts = re.split(r'===\s*PAGE\s+(\d+)\s*===', content)
    for i in range(1, len(parts), 2):
        pn = int(parts[i])
        pages_dict[pn] = parts[i+1].strip()
    return pages_dict

corrected_pages = parse_corrected_text(corrected_path)
all_corrected_lines = []
for pn in sorted(corrected_pages.keys()):
    if pn > 10:
        continue
    for line in corrected_pages[pn].split('\n'):
        s = line.strip()
        if s:
            all_corrected_lines.append(s)
print(f"Loaded {len(all_corrected_lines)} corrected lines from pages 1-10.")

# ── Text extraction and precomputation ────────────────────────────────────────
def get_decoded_page_bytes(page_obj):
    contents = page_obj.get("/Contents")
    if contents is None:
        return b""
    if isinstance(contents, pikepdf.Array):
        return b"".join(c.read_bytes() for c in contents)
    return contents.read_bytes()

def precompute_page_mcid_texts(fitz_page, page_stream_text):
    h = fitz_page.rect.height
    w = fitz_page.rect.width
    
    # 1. Extract MCID positions
    mcid_positions = {}
    matches = re.finditer(r'(?:/\w+\s+)?<<[^>]*?/MCID\s+(\d+)[^>]*?>>\s*BDC(.*?)EMC', page_stream_text, re.DOTALL)
    for m in matches:
        mcid = int(m.group(1))
        block = m.group(2)
        tms = list(re.finditer(
            r'([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+Tm',
            block))
        if tms:
            last = tms[-1]
            mcid_positions[mcid] = (float(last.group(5)), float(last.group(6)))
            
    # 2. Group MCIDs by line (Y coordinate within 5 pixels)
    lines = []
    for mcid, (tx, ty) in mcid_positions.items():
        fy = h - ty
        found = False
        for line in lines:
            if abs(line['fy'] - fy) < 5:
                line['mcids'].append({'mcid': mcid, 'tx': tx, 'ty': ty, 'fy': fy})
                found = True
                break
        if not found:
            lines.append({'fy': fy, 'mcids': [{'mcid': mcid, 'tx': tx, 'ty': ty, 'fy': fy}]})
            
    # Sort each line by X coordinate
    for line in lines:
        line['mcids'].sort(key=lambda x: x['tx'])
        
    # 3. Get all words on the page
    all_words = fitz_page.get_text('words')
    
    # 4. Map each MCID to its words within its X/Y boundaries
    mcid_texts = {}
    for line in lines:
        mcids_in_line = line['mcids']
        fy = line['fy']
        for i, m_info in enumerate(mcids_in_line):
            mcid = m_info['mcid']
            tx = m_info['tx']
            x_start = tx - 3
            x_end = w
            if i + 1 < len(mcids_in_line):
                x_end = mcids_in_line[i+1]['tx'] - 2
                
            m_words = []
            for w_tup in all_words:
                wx0, wy0, wx1, wy1, wtxt = w_tup[0], w_tup[1], w_tup[2], w_tup[3], w_tup[4]
                w_mid_y = (wy0 + wy1) / 2.0
                if abs(w_mid_y - fy) < 8:
                    if x_start <= wx0 < x_end:
                        m_words.append(wtxt)
            mcid_texts[mcid] = ' '.join(m_words)
            
    return mcid_texts

# ── Matching helpers ──────────────────────────────────────────────────────────
def clean(t):
    return ' '.join(t.split()).strip() if t else ""

def find_best_match(ocr_text, threshold=0.55):
    if not ocr_text or len(clean(ocr_text)) < 2:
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
    # If the ocr is a small subset or highly similar, check sequence ratio
    return difflib.SequenceMatcher(None, a, b).ratio() < 0.98

def safe_print(label, text):
    try:
        print(f"    {label}: {repr(text[:80])}")
    except Exception:
        print(f"    {label}: [unprintable]")

# ── ParentTree helpers ─────────────────────────────────────────────────────────
def build_parent_tree_map(struct_root):
    pt = struct_root["/ParentTree"]
    nums = pt["/Nums"]
    result = {}
    for i in range(0, len(nums), 2):
        key = int(nums[i])
        val = nums[i+1]
        result[key] = val
    return nums, result

def update_parent_tree(pt_map, struct_parents_key, mcid, new_ref):
    if struct_parents_key not in pt_map:
        return False
    arr = pt_map[struct_parents_key]
    if mcid >= len(arr):
        # Extend array if needed (should not happen in normal PDFs)
        while len(arr) <= mcid:
            arr.append(None)
    arr[mcid] = new_ref
    return True

# ── Recursive page index resolution ───────────────────────────────────────────
page_idx_cache = {}
def get_page_idx_recursive(elem, pages):
    if not hasattr(elem, 'keys'):
        return None
    ref = elem.objgen
    if ref in page_idx_cache:
        return page_idx_cache[ref]
    
    # 1. Direct /Pg key
    pg = elem.get('/Pg')
    if pg is not None:
        for pi, p in enumerate(pages):
            if p.objgen == pg.objgen:
                page_idx_cache[ref] = pi
                return pi
                
    # 2. Check children in /K
    k = elem.get('/K')
    if k is not None:
        if isinstance(k, pikepdf.Array):
            for child in k:
                res = get_page_idx_recursive(child, pages)
                if res is not None:
                    page_idx_cache[ref] = res
                    return res
        elif isinstance(k, pikepdf.Dictionary):
            res = get_page_idx_recursive(k, pages)
            if res is not None:
                page_idx_cache[ref] = res
                return res
                
    # 3. Check parent in /P
    parent = elem.get('/P')
    if parent is not None:
        res = get_page_idx_recursive(parent, pages)
        if res is not None:
            page_idx_cache[ref] = res
            return res
            
    return None

# ── Extract leaf MCIDs under an element ───────────────────────────────────────
def get_leaf_mcids(elem):
    if isinstance(elem, int):
        return [elem]
    if not hasattr(elem, 'keys'):
        return []
    k = elem.get('/K')
    if k is None:
        return []
    if isinstance(k, int):
        return [k]
    if isinstance(k, pikepdf.Array):
        mcids = []
        for item in k:
            mcids.extend(get_leaf_mcids(item))
        return mcids
    if isinstance(k, pikepdf.Dictionary):
        return get_leaf_mcids(k)
    return []

# ── Main rewritter ────────────────────────────────────────────────────────────
print("Opening PDF files...")
fitz_doc = fitz.open(pdf_input)

stats = {
    "span_added_single": 0,
    "span_added_array": 0,
    "span_at_updated": 0,
    "skipped": 0,
    "no_match": 0,
    "no_diff": 0,
    "processed_elems": 0
}

with pikepdf.open(pdf_input) as pdf:
    pages = list(pdf.pages)
    struct_root = pdf.Root["/StructTreeRoot"]
    
    # Build ParentTree mapping
    pt_nums, pt_map = build_parent_tree_map(struct_root)
    print(f"Loaded ParentTree with {len(pt_map)} entries.")
    
    # Pre-decode page content streams and precompute MCID texts
    print("Precomputing MCID text mappings for pages 1-10...")
    page_mcid_texts = {}
    for pi in range(min(10, len(pages))):
        fitz_pg = fitz_doc[pi]
        raw = get_decoded_page_bytes(pages[pi])
        stream_text = raw.decode('latin-1', errors='replace')
        page_mcid_texts[pi] = precompute_page_mcid_texts(fitz_pg, stream_text)
        print(f"  Page {pi+1}: Precomputed {len(page_mcid_texts[pi])} MCID text segments.")
        
    processed_refs = set()
    
    def process_structure_element(elem):
        if not hasattr(elem, 'keys'):
            return
        
        ref = elem.objgen
        if ref in processed_refs:
            return
        processed_refs.add(ref)
        
        # Get page index
        page_idx = get_page_idx_recursive(elem, pages)
        if page_idx is None or page_idx >= 10:
            # If it's on page 11+, still recurse to children to see if they are on pages 1-10
            k = elem.get("/K")
            if k is not None:
                if isinstance(k, pikepdf.Array):
                    for child in k: process_structure_element(child)
                elif isinstance(k, pikepdf.Dictionary):
                    process_structure_element(k)
            return
            
        s_type = str(elem.get("/S", "?"))
        k_val = elem.get("/K")
        sp_key = pages[page_idx].get("/StructParents")
        if sp_key is not None:
            sp_key = int(sp_key)
            
        stats["processed_elems"] += 1
        
        # Determine leaf MCIDs and combined OCR text
        leaf_mcids = get_leaf_mcids(elem)
        ocr_parts = []
        for mcid in leaf_mcids:
            txt = page_mcid_texts[page_idx].get(mcid, "")
            if txt:
                ocr_parts.append(txt)
        ocr_text = " ".join(ocr_parts).strip()
        
        # Try to find a spelling correction match
        has_error = False
        best_match = None
        score = 0.0
        if ocr_text:
            best_match, score = find_best_match(ocr_text)
            if best_match and meaningfully_differs(ocr_text, best_match):
                has_error = True
                
        # ── PROCESS THE ELEMENT ───────────────────────────────────────────────
        if has_error:
            # Case A: Already a /Span element -> update /ActualText
            if s_type == "/Span":
                print(f"  Pg{page_idx+1} [{s_type}] obj={ref} (score={score:.2f}) -> UPDATE Span ActualText")
                safe_print("OCR", ocr_text)
                safe_print("COR", best_match)
                elem["/ActualText"] = pikepdf.String(best_match)
                stats["span_at_updated"] += 1
                
            # Case B: Non-Span with a single MCID
            elif isinstance(k_val, int):
                mcid = k_val
                print(f"  Pg{page_idx+1} [{s_type}] obj={ref} MCID={mcid} (score={score:.2f}) -> ADDING SPAN WRAPPER")
                safe_print("OCR", ocr_text)
                safe_print("COR", best_match)
                
                # Create the /Span child
                span_dict = pikepdf.Dictionary(
                    S=pikepdf.Name("/Span"),
                    K=pikepdf.Integer(mcid),
                    P=elem,
                    Pg=elem["/Pg"],
                    ActualText=pikepdf.String(best_match)
                )
                span_obj = pdf.make_indirect(span_dict)
                elem["/K"] = pikepdf.Array([span_obj])
                
                # Update ParentTree mapping
                if sp_key is not None:
                    update_parent_tree(pt_map, sp_key, mcid, span_obj)
                stats["span_added_single"] += 1
                
            # Case C: Non-Span with an array of integers (MCIDs)
            elif isinstance(k_val, pikepdf.Array) and all(isinstance(x, int) for x in k_val):
                mcids_list = [int(x) for x in k_val]
                print(f"  Pg{page_idx+1} [{s_type}] obj={ref} MCIDs={mcids_list} (score={score:.2f}) -> ADDING ARRAY SPAN WRAPPER")
                safe_print("OCR", ocr_text)
                safe_print("COR", best_match)
                
                # Create the /Span child
                span_dict = pikepdf.Dictionary(
                    S=pikepdf.Name("/Span"),
                    K=pikepdf.Array([pikepdf.Integer(m) for m in mcids_list]),
                    P=elem,
                    Pg=elem["/Pg"],
                    ActualText=pikepdf.String(best_match)
                )
                span_obj = pdf.make_indirect(span_dict)
                elem["/K"] = pikepdf.Array([span_obj])
                
                # Update ParentTree mapping for all MCIDs
                if sp_key is not None:
                    for mcid in mcids_list:
                        update_parent_tree(pt_map, sp_key, mcid, span_obj)
                stats["span_added_array"] += 1
                
            else:
                # If /K contains sub-elements, do not wrap the element itself.
                # Recurse into children and let them correct their own text.
                pass
        
        # ── RECURSE INTO CHILDREN ─────────────────────────────────────────────
        # Note: if Case B or C was applied, the new /K is [span_obj], which is a child.
        # We don't need to recurse into the new span_obj because we just created it with correct ActualText.
        # But if we didn't rewrite /K, recurse into its children.
        if not (has_error and s_type != "/Span" and (isinstance(k_val, int) or (isinstance(k_val, pikepdf.Array) and all(isinstance(x, int) for x in k_val)))):
            k = elem.get("/K")
            if k is not None:
                if isinstance(k, pikepdf.Array):
                    for child in k:
                        process_structure_element(child)
                elif isinstance(k, pikepdf.Dictionary):
                    process_structure_element(k)
                    
    # Start recursive processing from root element
    doc_elem = struct_root["/K"]
    if isinstance(doc_elem, pikepdf.Array):
        for item in doc_elem:
            process_structure_element(item)
    else:
        process_structure_element(doc_elem)
        
    fitz_doc.close()
    
    print("\n" + "="*70)
    print(f"Total elements processed on pages 1-10:          {stats['processed_elems']}")
    print(f"New /Span elements added (wrapped single MCID):  {stats['span_added_single']}")
    print(f"New /Span elements added (wrapped MCID array):   {stats['span_added_array']}")
    print(f"Existing /Span elements updated:                  {stats['span_at_updated']}")
    print("="*70)
    
    total_changes = stats['span_added_single'] + stats['span_added_array'] + stats['span_at_updated']
    if total_changes > 0:
        print(f"\nSaving to: {pdf_output}")
        pdf.save(pdf_output)
        print("PDF saved successfully!")
    else:
        print("\nNo spelling corrections were applied.")
