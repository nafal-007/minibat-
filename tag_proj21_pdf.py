import fitz
import pikepdf
import json
import re
import os

# Phrase-level spelling corrections for headers and names/positions
PHRASE_CORRECTIONS = {
    "Wort Unit˸ j": "Work Unit:",
    "Wort Unit˸": "Work Unit:",
    "Pfeaaa apacify tha name and poattton tor": "Please specify the name and position for",
    "Comments˸": "Comments:",
    "Nome": "Name",
    "Rate VT2 Hour*": "Rate VT2 Hours",
    "VT2 Hours Benefit Rale": "VT2 Hours Benefit Rate",
    
    "Darnel MÇchn": "Daniel Machin",
    "T mot by Stocxanj": "Timothy Stockard",
    "Ar m'n KobiUS": "Armin Kobilus",
    "Marily n Morrison [ Code Officer": "Marilyn Morrison | Code Officer",
    "Marily n Morrison": "Marilyn Morrison",
    "Mat! Orth": "Matt Orth",
    "Patrik MÆfcado ! \x93Ç": "Patrick Mercado",
    "Patrik MÆfcado": "Patrick Mercado",
    "W*am Payre 1 TkaHl": "William Payne | Team 1",
    "W*am Payre": "William Payne",
    "Robb Liguori | Coda Dffiew": "Robb Liguori | Code Official",
    "Robb Liguori": "Robb Liguori",
    "Natali* McDonald | Team ˺": "Natasha McDonald | Team 3",
    "Natali* McDonald": "Natasha McDonald",
    
    "| Team 10": "Team 10",
    "| Building Inspector": "Building Inspector",
    "| Plans Examiner": "Plans Examiner",
    "| Team 1": "Team 1",
    "| FiÆki Suetter": "Field Surveyor",
    "| mmi": "Team 1",
    "Ç.n pi pro pes |": "Plans Examiner",
}

# Clean trailing OCR noise from words/cells
def clean_trailing_noise(text):
    # Strip trailing exclamation marks and trailing hex garbage from OCR names/text
    text = re.sub(r'\s*!\s*[\x93\x1e\x7f\x80-\xffÇ\x92\x94]+$', '', text)
    # Strip noise like '*' or '!' at the end of numbers
    text = re.sub(r'(?<=\d)\s*[*!|\[\]~_^]$', '', text)
    return text.strip()

# Main spelling correction logic
def clean_text(text):
    # 1. Clean trailing noise first
    text = clean_trailing_noise(text)
    
    # 2. Phrase-level corrections
    for k, v in PHRASE_CORRECTIONS.items():
        if text.strip() == k:
            text = v
            break
        if k in text:
            text = text.replace(k, v)
            
    # 3. Character-level replacements for subset font glyphs
    trans = {
        '˶': '8',
        'ˣ': '7',
        '˵': '5',
        'ˤ': '6',
        '˺': '3',
        '˸': ':',
        '˹': '9',
        '⁃': '-',
        '\u2061': '',  # Remove zero-width space
    }
    for c, r in trans.items():
        text = text.replace(c, r)
        
    # Clean up double/multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# Remove BT to ET text objects from the content stream
def strip_text_objects(contents_bytes):
    out = bytearray()
    i = 0
    n = len(contents_bytes)
    in_string = False
    in_hex = False
    in_text_object = False
    escape = False
    paren_depth = 0
    
    while i < n:
        b = contents_bytes[i:i+1]
        if in_string:
            if escape:
                escape = False
            elif b == b'\\':
                escape = True
            elif b == b'(':
                paren_depth += 1
            elif b == b')':
                paren_depth -= 1
                if paren_depth == 0:
                    in_string = False
            if not in_text_object:
                out.extend(b)
            i += 1
        elif in_hex:
            if b == b'>':
                in_hex = False
            if not in_text_object:
                out.extend(b)
            i += 1
        else:
            if b == b'(':
                in_string = True
                paren_depth = 1
                if not in_text_object:
                    out.extend(b)
                i += 1
            elif b == b'<' and i + 1 < n and contents_bytes[i+1:i+2] != b'<':
                in_hex = True
                if not in_text_object:
                    out.extend(b)
                i += 1
            elif b == b'B' and i + 1 < n and contents_bytes[i+1:i+2] == b'T':
                before_ok = (i == 0 or contents_bytes[i-1:i] in b' \t\r\n()<>[]{}/%')
                after_ok = (i + 2 == n or contents_bytes[i+2:i+3] in b' \t\r\n()<>[]{}/%')
                if before_ok and after_ok:
                    in_text_object = True
                    i += 2
                else:
                    if not in_text_object:
                        out.extend(b)
                    i += 1
            elif b == b'E' and i + 1 < n and contents_bytes[i+1:i+2] == b'T':
                before_ok = (i == 0 or contents_bytes[i-1:i] in b' \t\r\n()<>[]{}/%')
                after_ok = (i + 2 == n or contents_bytes[i+2:i+3] in b' \t\r\n()<>[]{}/%')
                if before_ok and after_ok:
                    in_text_object = False
                    i += 2
                else:
                    if not in_text_object:
                        out.extend(b)
                    i += 1
            else:
                if not in_text_object:
                    out.extend(b)
                i += 1
    return bytes(out)

def main():
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21_tagged.pdf"
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    # 1. Load the perfect structure JSON
    with open(json_path, encoding='utf-8') as f:
        structure_data = json.load(f)
        
    # Open documents
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Define Helvetica WinAnsi font resource
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    
    # Setup resources on all pages
    num_pages = len(pdf.pages)
    for page_idx in range(num_pages):
        page = pdf.pages[page_idx]
        page.obj.StructParents = page_idx
        if '/Resources' not in page.obj:
            page.obj.Resources = pikepdf.Dictionary()
        if '/Font' not in page.obj.Resources:
            page.obj.Resources.Font = pikepdf.Dictionary()
        page.obj.Resources.Font.F1 = font_ref
        
    # Document Root element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    
    # Track stream parts and structure elements mapped to MCID for each page
    all_page_stream_parts = [[] for _ in range(num_pages)]
    all_page_struct_elems = [[] for _ in range(num_pages)]
    
    # First, let's parse page-level mcid words from the perfect JSON
    page_mcids_words = {i: {} for i in range(num_pages)}
    
    def extract_mcid_words(node):
        if "MCID" in node and "Words" in node:
            pg = node["Page"]
            mcid = node["MCID"]
            if pg != -1:
                page_mcids_words[pg][mcid] = node["Words"]
        for kid in node.get("Kids", []):
            if isinstance(kid, dict):
                extract_mcid_words(kid)
                
    extract_mcid_words(structure_data)
    
    # Helper to scale coordinates and render words inside content streams
    def render_words_for_mcid(page_idx, old_mcid, words, parent_ref, parent_type, force_no_span=False):
        page_obj = pdf.pages[page_idx].obj
        page_struct_elems = all_page_struct_elems[page_idx]
        stream_parts = all_page_stream_parts[page_idx]
        
        # 1. Check spelling and identify spelling mistake
        original_text = " ".join(w["Text"] for w in words).strip()
        cleaned_text = clean_text(original_text)
        
        is_spelling_mistake = False
        if original_text and cleaned_text != original_text and not force_no_span:
            is_spelling_mistake = True
            
        # Allocate a new MCID for this page
        mcid = len(page_struct_elems)
        page_struct_elems.append(None)  # Placeholder
        
        # Page size and scaling calculations
        page_proj_h = float(doc_fitz[page_idx].rect.height)
        page_proj_w = float(doc_fitz[page_idx].rect.width)
        
        # Dimensions of the sample tagged PDF
        page_sample_w = 1184.050048828125 if page_idx == 0 else 1183.699951171875
        page_sample_h = 920.5 if page_idx == 0 else 919.7999877929688
        
        scale_x = page_proj_w / page_sample_w
        scale_y = page_proj_h / page_sample_h
        
        # Output Marked Content Block
        tag_name = parent_type if not is_spelling_mistake else "Span"
        mcid_bytes = f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n"
        stream_parts.append(mcid_bytes.encode('ascii'))
        
        for w in words:
            # Scale coordinates dynamically
            w_x = w["X"] * scale_x
            w_y = w["Y"] * scale_y
            w_w = w["W"] * scale_x
            w_h = w["H"] * scale_y
            
            # PDF user space coordinate: starts from bottom
            y_pdf = page_proj_h - (w_y + w_h)
            
            # Scaled font size
            font_size = w_h
            
            # Escape parenthesis and backslash
            escaped_text = w["Text"].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            word_bytes = f"/F1 {font_size:.2f} Tf\n3 Tr\n1 0 0 1 {w_x:.2f} {y_pdf:.2f} Tm\n({escaped_text} ) Tj\n".encode('windows-1252', errors='replace')
            stream_parts.append(word_bytes)
            
        stream_parts.append(b"ET\nQ\nEMC\n")
        
        # 2. Return structure mapping
        if is_spelling_mistake:
            # Wrap the MCID in a newly created /Span with /Alt text
            span_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Span,
                Pg=page_obj,
                Alt=cleaned_text,
                K=mcid,
                P=parent_ref
            )
            span_ref = pdf.make_indirect(span_elem)
            page_struct_elems[mcid] = span_ref
            return span_ref
        else:
            # Direct MCID map
            page_struct_elems[mcid] = parent_ref
            return mcid

    # Recursive structure tree builder
    def build_struct_elem(node, parent_ref):
        if isinstance(node, dict):
            node_type = node.get("Type")
            elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name('/' + node_type),
                P=parent_ref
            )
            
            pg_idx = node.get("Page", -1)
            if pg_idx != -1:
                elem.Pg = pdf.pages[pg_idx].obj
                
            c_span = node.get("ColSpan")
            r_span = node.get("RowSpan")
            if c_span is not None or r_span is not None:
                elem.A = pikepdf.Dictionary(O=pikepdf.Name.Table)
                if c_span is not None:
                    elem.A.ColSpan = c_span
                if r_span is not None:
                    elem.A.RowSpan = r_span
                
            spelling_handled = False
            if node_type == "Span" and "Words" in node:
                original_text = " ".join(w["Text"] for w in node["Words"]).strip()
                cleaned_text = clean_text(original_text)
                if original_text and cleaned_text != original_text:
                    elem.Alt = cleaned_text
                    spelling_handled = True
                    
            if "Alt" in node:
                # Keep Alt from JSON if it was already set (but run spelling correction on it too)
                elem.Alt = clean_text(node["Alt"])
                
            elem_ref = pdf.make_indirect(elem)
            
            if "MCID" in node:
                mcid = node["MCID"]
                words = node.get("Words", [])
                new_mcid = render_words_for_mcid(pg_idx, mcid, words, elem_ref, node_type, force_no_span=spelling_handled)
                elem.K = new_mcid
            elif "Kids" in node:
                kids_refs = []
                for kid in node["Kids"]:
                    if isinstance(kid, int):
                        mcid = kid
                        words = page_mcids_words[pg_idx].get(mcid, [])
                        new_mcid = render_words_for_mcid(pg_idx, mcid, words, elem_ref, node_type)
                        kids_refs.append(new_mcid)
                    else:
                        kid_ref = build_struct_elem(kid, elem_ref)
                        kids_refs.append(kid_ref)
                elem.K = kids_refs[0] if len(kids_refs) == 1 else pikepdf.Array(kids_refs)
                
            return elem_ref

    # 2. Rebuild structural tree
    print("Rebuilding logical tag tree structure...")
    document_kids = []
    for kid in structure_data.get("Kids", []):
        kid_ref = build_struct_elem(kid, doc_ref)
        document_kids.append(kid_ref)
        
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Build ParentTree
    print("Constructing ParentTree mapping...")
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(num_pages):
        parent_tree_nums.append(page_idx)
        parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[page_idx])))
        
    parent_tree = pikepdf.Dictionary(Nums=parent_tree_nums)
    parent_tree_ref = pdf.make_indirect(parent_tree)
    
    # StructTreeRoot
    struct_tree_root = pikepdf.Dictionary(
        Type=pikepdf.Name.StructTreeRoot,
        RoleMap=pikepdf.Dictionary(),
        K=doc_ref,
        ParentTree=parent_tree_ref
    )
    struct_tree_root_ref = pdf.make_indirect(struct_tree_root)
    doc_elem.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # 3. Strip old content text streams and draw the new invisible text layer
    print("Stripping original OCR text and writing new invisible text layer...")
    for page_idx in range(num_pages):
        page = pdf.pages[page_idx]
        contents_bytes = b""
        if isinstance(page.obj.Contents, pikepdf.Array):
            for stream in page.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        
        # Wrap background image/graphics in an Artifact block so screen readers ignore them
        artifact_stripped_bytes = b"/Artifact << /Type /Pagination >> BDC\n" + stripped_bytes + b"\nEMC\n"
        
        # Append newly generated invisible text stream parts
        new_stream_bytes = b"".join(all_page_stream_parts[page_idx])
        
        # Save merged content stream
        page.obj.Contents = pdf.make_stream(artifact_stripped_bytes + b"\n" + new_stream_bytes)
        
    # Save the output PDF
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.save(output_path)
    print(f"Successfully generated tagged PDF: {output_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
