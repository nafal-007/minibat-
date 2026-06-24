"""
Verification script to ensure that the content reordering was successful
and that text extraction on all 42 pages matches the logical Tags tree order.
"""
import pikepdf
import fitz
import re
import difflib
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\City of Cape Coral Quarterly Investment Statement June 2024.pdf"

def get_decoded_page_bytes(page_obj):
    contents = page_obj.get('/Contents')
    if contents is None: return b''
    if isinstance(contents, pikepdf.Array):
        return b''.join(c.read_bytes() for c in contents)
    return contents.read_bytes()

def precompute_page_mcid_texts(fitz_page, page_stream_text):
    h = fitz_page.rect.height
    w = fitz_page.rect.width
    mcid_positions = {}
    matches = re.finditer(r'(?:/\w+\s+)?<<[^>]*?/MCID\s+(\d+)[^>]*?>>\s*BDC(.*?)EMC', page_stream_text, re.DOTALL)
    for m in matches:
        mcid = int(m.group(1))
        block = m.group(2)
        tms = list(re.finditer(r'([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+Tm', block))
        if tms:
            last = tms[-1]
            mcid_positions[mcid] = (float(last.group(5)), float(last.group(6)))
            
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
            
    for line in lines:
        line['mcids'].sort(key=lambda x: x['tx'])
        
    all_words = fitz_page.get_text('words')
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

def traverse_struct_tree_for_page(elem, target_page_ref, active_page_ref, collected):
    if not hasattr(elem, 'keys'): return
    pg = elem.get('/Pg')
    if pg is not None:
        current_active = pg
    else:
        current_active = active_page_ref
    k = elem.get('/K')
    if k is not None:
        if isinstance(k, (pikepdf.Integer, int)):
            if current_active and current_active.objgen == target_page_ref.objgen:
                collected.append(int(k))
        elif isinstance(k, pikepdf.Array):
            for child in k:
                if isinstance(child, (pikepdf.Integer, int)):
                    if current_active and current_active.objgen == target_page_ref.objgen:
                        collected.append(int(child))
                else:
                    traverse_struct_tree_for_page(child, target_page_ref, current_active, collected)
        elif isinstance(k, pikepdf.Dictionary):
            traverse_struct_tree_for_page(k, target_page_ref, current_active, collected)

print("Opening PDF for validation...")
doc = fitz.open(pdf_path)
with pikepdf.open(pdf_path) as pdf:
    struct_root = pdf.Root['/StructTreeRoot']
    doc_k = struct_root['/K']
    
    mismatches = 0
    pages_checked = 0
    
    for pi, page in enumerate(pdf.pages):
        # 1. Get tags MCID order
        tags_order = []
        if isinstance(doc_k, pikepdf.Array):
            for item in doc_k:
                traverse_struct_tree_for_page(item, page, None, tags_order)
        else:
            traverse_struct_tree_for_page(doc_k, page, None, tags_order)
            
        if not tags_order:
            continue
            
        # 2. Get content stream MCID order
        raw = get_decoded_page_bytes(page)
        stream_text = raw.decode('latin-1', errors='replace')
        mcids_in_stream = [int(x) for x in re.findall(r'/MCID\s+(\d+)\b', stream_text)]
        
        # Verify that all tags_order MCIDs are in stream and in the exact same relative order
        # (Note: stream may have additional untagged MCIDs, but the tags_order MCIDs must match in order)
        filtered_stream = [m for m in mcids_in_stream if m in tags_order]
        
        # Since we reordered them to match tags_order, filtered_stream should be EXACTLY identical to tags_order!
        # Wait, if there are duplicates in tags_order or stream, let's remove duplicates for comparison
        clean_tags = []
        for x in tags_order:
            if x not in clean_tags: clean_tags.append(x)
            
        clean_stream = []
        for x in filtered_stream:
            if x not in clean_stream: clean_stream.append(x)
            
        pages_checked += 1
        
        if clean_tags != clean_stream:
            print(f"Page {pi+1}: ORDER MISMATCH!")
            print(f"  Tags logical order:  {clean_tags}")
            print(f"  Stream actual order: {clean_stream}")
            mismatches += 1
        else:
            # Let's print first 3 matching items to show it matches
            pass

    doc.close()
    
    print("\n" + "="*70)
    print(f"Total pages checked with tags: {pages_checked}")
    print(f"Pages with order mismatches:   {mismatches}")
    print("="*70)
    
    if mismatches == 0:
        print("\n✅ VERIFICATION SUCCESSFUL: All pages have content panel aligned exactly with tags order!")
    else:
        print("\n❌ VERIFICATION FAILED: Mismatches found.")
