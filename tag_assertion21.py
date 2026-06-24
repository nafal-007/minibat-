import fitz
import pikepdf
import re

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

def tag_pdf():
    # File paths
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21_tagged_v3.pdf"
    
    # Open documents
    doc_fitz = fitz.open(input_path)
    page_fitz = doc_fitz[0]
    pdf_h = float(page_fitz.rect.height)
    
    # Extract native words
    native_words = page_fitz.get_text("words")
    print(f"Extracted {len(native_words)} native words.")
    
    # Construct modified words list
    # We merge Po(186), l(187), i(188), c(189), e(190) and the narrow span
    words = []
    i = 0
    while i < len(native_words):
        w = native_words[i]
        if i == 186:
            # Combined word for Police Administration
            words.append({
                "Text": "Po l i c e  Administration",
                "X": 73.735,
                "Y": 185.440,
                "W": 123.124 - 73.735,
                "H": 197.934 - 185.440
            })
            i += 5
        else:
            words.append({
                "Text": w[4],
                "X": w[0],
                "Y": w[1],
                "W": w[2] - w[0],
                "H": w[3] - w[1]
            })
            i += 1
            
    print(f"Constructed {len(words)} words after combining split tokens.")
    
    # Open pikepdf
    pdf = pikepdf.Pdf.open(input_path)
    page = pdf.pages[0]
    page.obj.StructParents = 0
    
    # Define Helvetica font resource
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    if '/Resources' not in page.obj:
        page.obj.Resources = pikepdf.Dictionary()
    if '/Font' not in page.obj.Resources:
        page.obj.Resources.Font = pikepdf.Dictionary()
    page.obj.Resources.Font.F1 = font_ref
    
    # State for writing content stream and logical structure tree
    stream_parts = []
    page_struct_elems = []
    
    # Root Document structure element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    # Spelling corrections dictionary
    CORRECTIONS = {
        "Refl": "Ref1",
        "Required1": "Required*",
        "GLDate:": "GL Date:",
        "999-00000-101001-00-9S-000000-000-000-BOA": "999-00000-101001-00-99-000000-000-000-BOA",
        "431521": "431621",
        "rejmbursement": "reimbursement",
        "SAAccountingXGrant": "S:\\Accounting\\Grant",
        "Rles\\FEMA\\Mutual": "Files\\FEMA\\Mutual",
        "ReimbursementUE": "Reimbursement\\",
        "Jto": ".xlsx",
        "Po l i c e  Administration": "Police Administration"
    }
    
    # Helper to render a block of words
    def render_mcid(words_subset, font_size=10.0, is_artifact=False):
        if is_artifact:
            # q/Q isolates render mode 3 so it cannot bleed into surrounding
            # page content and alter contrast of figures/fonts
            mcid_bytes = f"/Artifact << /Type /Pagination >> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
        else:
            mcid = len(page_struct_elems)
            mcid_bytes = f"/Span <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
            page_struct_elems.append(None) # Placeholder
            
        stream_parts.append(mcid_bytes)
        
        for w in words_subset:
            x_pdf = float(w["X"])
            y_pdf = pdf_h - (float(w["Y"]) + float(w["H"]))
            escaped_text = w["Text"].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            word_bytes = f"1 0 0 1 {x_pdf:.2f} {y_pdf:.2f} Tm\n({escaped_text} ) Tj\n".encode('windows-1252', errors='replace')
            stream_parts.append(word_bytes)
            
        stream_parts.append(b"ET\nQ\nEMC\n")
        return None if is_artifact else mcid
        
    # Helper to process a content block and apply a sentence/cell-level Alt text Span if needed
    def process_content_block(words_subset, parent_ref, font_size=10.0):
        if not words_subset:
            return None
            
        has_misspelling = any(w["Text"] in CORRECTIONS for w in words_subset)
        
        if has_misspelling:
            # Render all words under a single MCID
            mcid = render_mcid(words_subset, font_size)
            
            # Construct corrected full sentence
            corrected_words = []
            for w in words_subset:
                txt = w["Text"]
                corrected_words.append(CORRECTIONS.get(txt, txt))
            corrected_sentence = " ".join(corrected_words)
            
            # Create a single Span structure element with Alt text for the entire sentence/cell
            span_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Span,
                Pg=page.obj,
                Alt=corrected_sentence,
                K=mcid,
                P=parent_ref
            )
            span_ref = pdf.make_indirect(span_elem)
            page_struct_elems[mcid] = span_ref
            return span_ref
        else:
            # Render normally without Span Alt text
            mcid = render_mcid(words_subset, font_size)
            page_struct_elems[mcid] = parent_ref
            return mcid

    # 1. H1 (Title) - words 0 to 4
    h1_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.H1,
        Pg=page.obj,
        P=doc_ref
    )
    h1_ref = pdf.make_indirect(h1_elem)
    h1_elem.K = process_content_block(words[0:5], h1_ref, font_size=12.0)
    document_kids.append(h1_ref)
    
    # 2. Paragraph (GL Date) - words 56 to 57 - has spelling mistake
    p_gl = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_gl_ref = pdf.make_indirect(p_gl)
    p_gl.K = process_content_block(words[56:58], p_gl_ref, font_size=10.0)
    document_kids.append(p_gl_ref)
    
    # 3. Left-side fields (second image) - 3 separate /P elements
    # Paragraph: Period 2 (words 11 to 12)
    p_period = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_period_ref = pdf.make_indirect(p_period)
    p_period.K = process_content_block(words[11:13], p_period_ref, font_size=9.0)
    document_kids.append(p_period_ref)
    
    # Paragraph: Year 2026 (words 23 to 24)
    p_year = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_year_ref = pdf.make_indirect(p_year)
    p_year.K = process_content_block(words[23:25], p_year_ref, font_size=9.0)
    document_kids.append(p_year_ref)
    
    # Paragraph: Tyler JE# 3142 (words 32 to 34)
    p_tyler = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_tyler_ref = pdf.make_indirect(p_tyler)
    p_tyler.K = process_content_block(words[32:35], p_tyler_ref, font_size=9.0)
    document_kids.append(p_tyler_ref)
    
    # 4. Right-side Table (first image) - 5 columns
    table1_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=page.obj,
        P=doc_ref
    )
    table1_ref = pdf.make_indirect(table1_elem)
    table1_kids = []
    
    # Row 0 (TH headers):
    # Col 0: words 5..6 (Char Allowed)
    # Col 1: words 7..8 (Reference Field)
    # Col 2: word 9 (Comment)
    # Col 3: word 10 (Char)
    # Col 4: empty
    t1_r0_cells = [
        (words[5:7], True), (words[7:9], True), ([words[9]], True),
        ([words[10]], True), ([], False)
    ]
    # Row 1 (TD):
    # Col 0: word 13 (6)
    # Col 1: words 14..16 (Refl (Jrnl Ref)) - has spelling mistake
    # Col 2: word 17 (Reimb)
    # Col 3: word 18 (5)
    # Col 4: words 19..22 (1st Box on Import)
    t1_r1_cells = [
        ([words[13]], False), (words[14:17], False), ([words[17]], False),
        ([words[18]], False), (words[19:23], False)
    ]
    # Row 2 (TD):
    # Col 0: word 25 (10)
    # Col 1: words 26..27 (Ref 2)
    # Col 2: empty
    # Col 3: word 28 (0)
    # Col 4: words 29..31 (Not on Import)
    t1_r2_cells = [
        ([words[25]], False), (words[26:28], False), ([], False),
        ([words[28]], False), (words[29:32], False)
    ]
    # Row 3 (TD):
    # Col 0: word 35 (12)
    # Col 1: word 36 (Ref3)
    # Col 2: empty
    # Col 3: word 37 (0)
    # Col 4: words 38..41 (2nd Box on Import)
    t1_r3_cells = [
        ([words[35]], False), ([words[36]], False), ([], False),
        ([words[37]], False), (words[38:42], False)
    ]
    # Row 4 (TD):
    # Col 0: word 42 (10)
    # Col 1: words 43..46 (Short Des (REF 4))
    # Col 2: words 47..48 (MutAid Rev)
    # Col 3: word 49 (10)
    # Col 4: words 50..55 (3rd Box on Import * Required1) - has spelling mistake
    t1_r4_cells = [
        ([words[42]], False), (words[43:47], False), (words[47:49], False),
        ([words[49]], False), (words[50:56], False)
    ]
    
    t1_rows = [t1_r0_cells, t1_r1_cells, t1_r2_cells, t1_r3_cells, t1_r4_cells]
    
    for r_idx, row_cells in enumerate(t1_rows):
        tr_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TR,
            Pg=page.obj,
            P=table1_ref
        )
        tr_ref = pdf.make_indirect(tr_elem)
        tr_kids = []
        
        for c_words, is_th in row_cells:
            cell_tag = pikepdf.Name.TH if is_th else pikepdf.Name.TD
            cell_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=cell_tag,
                Pg=page.obj,
                P=tr_ref
            )
            cell_ref = pdf.make_indirect(cell_elem)
            if c_words:
                cell_elem.K = process_content_block(c_words, cell_ref, font_size=9.0)
            tr_kids.append(cell_ref)
            
        tr_elem.K = pikepdf.Array(tr_kids)
        table1_kids.append(tr_ref)
        
    table1_elem.K = pikepdf.Array(table1_kids)
    document_kids.append(table1_ref)
    
    # 5. Main Table (Table) - 10 columns
    table2_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=page.obj,
        P=doc_ref
    )
    table2_ref = pdf.make_indirect(table2_elem)
    table2_kids = []
    
    # Row 0 (TH headers):
    t2_r0_cells = [
        ([words[58]], True), (words[59:61], True), ([words[61]], True),
        (words[62:64], True), (words[64:66], True), (words[66:68], True),
        (words[68:70], True), ([words[70]], True), ([words[71]], True),
        (words[72:74], True)
    ]
    # Row 1 (TD):
    t2_r1_cells = [
        ([words[74]], False), (words[75:77], False), ([words[77]], False),
        (words[78:81], False), ([], False), ([], False),
        ([words[81]], False), ([words[82]], False), ([], False),
        (words[83:87], False)
    ]
    # Row 2 (TD):
    t2_r2_cells = [
        ([words[87]], False), (words[88:91], False), ([words[91]], False),
        (words[92:94], False), ([], False), ([], False),
        ([words[94]], False), ([], False), ([words[95]], False),
        (words[96:100], False)
    ]
    # Row 3 (TD):
    t2_r3_cells = [
        ([words[100]], False), (words[101:103], False), ([words[103]], False),
        (words[104:106], False), ([], False), ([], False),
        ([words[106]], False), ([], False), ([words[107]], False),
        (words[108:112], False)
    ]
    # Row 4 (TD):
    t2_r4_cells = [
        ([words[112]], False), (words[113:115], False), ([words[115]], False),
        (words[116:118], False), ([], False), ([], False),
        ([words[118]], False), ([], False), ([words[119]], False),
        (words[120:124], False)
    ]
    # Row 5 (TD):
    t2_r5_cells = [
        ([words[124]], False), ([words[186]], False), ([words[125]], False), # Note: index 186 is combined Police Administration
        (words[126:128], False), ([], False), ([], False),
        ([words[128]], False), ([], False), ([words[129]], False),
        (words[130:134], False)
    ]
    
    # Append Rows 0 to 5 of Table 2
    t2_rows = [t2_r0_cells, t2_r1_cells, t2_r2_cells, t2_r3_cells, t2_r4_cells, t2_r5_cells]
    
    for r_idx, row_cells in enumerate(t2_rows):
        tr_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TR,
            Pg=page.obj,
            P=table2_ref
        )
        tr_ref = pdf.make_indirect(tr_elem)
        tr_kids = []
        
        for c_words, is_th in row_cells:
            cell_tag = pikepdf.Name.TH if is_th else pikepdf.Name.TD
            cell_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=cell_tag,
                Pg=page.obj,
                P=tr_ref
            )
            cell_ref = pdf.make_indirect(cell_elem)
            if c_words:
                cell_elem.K = process_content_block(c_words, cell_ref, font_size=8.5)
            tr_kids.append(cell_ref)
            
        tr_elem.K = pikepdf.Array(tr_kids)
        table2_kids.append(tr_ref)
        
    # Row 6: Totals Row (with ColSpan 7)
    tr_totals = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TR,
        Pg=page.obj,
        P=table2_ref
    )
    tr_totals_ref = pdf.make_indirect(tr_totals)
    tr_totals_kids = []
    
    # 1. TOTALS cell (ColSpan=7)
    td_totals = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page.obj,
        P=tr_totals_ref,
        A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=7)
    )
    td_totals_ref = pdf.make_indirect(td_totals)
    td_totals.K = process_content_block([words[134]], td_totals_ref, font_size=8.5)
    tr_totals_kids.append(td_totals_ref)
    
    # 2. Debit Total cell
    td_debit = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page.obj,
        P=tr_totals_ref
    )
    td_debit_ref = pdf.make_indirect(td_debit)
    td_debit.K = process_content_block([words[135]], td_debit_ref, font_size=8.5)
    tr_totals_kids.append(td_debit_ref)
    
    # 3. Credit Total cell
    td_credit = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page.obj,
        P=tr_totals_ref
    )
    td_credit_ref = pdf.make_indirect(td_credit)
    td_credit.K = process_content_block([words[136]], td_credit_ref, font_size=8.5)
    tr_totals_kids.append(td_credit_ref)
    
    # 4. Explanation cell (empty)
    td_empty = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page.obj,
        P=tr_totals_ref
    )
    td_empty_ref = pdf.make_indirect(td_empty)
    tr_totals_kids.append(td_empty_ref)
    
    tr_totals.K = pikepdf.Array(tr_totals_kids)
    table2_kids.append(tr_totals_ref)
    
    table2_elem.K = pikepdf.Array(table2_kids)
    document_kids.append(table2_ref)
    
    # 6. Bottom Description Paragraphs:
    # Description 1: words 137 to 159 - has spelling mistake
    p_desc1 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_desc1_ref = pdf.make_indirect(p_desc1)
    p_desc1.K = process_content_block(words[137:160], p_desc1_ref, font_size=9.0)
    document_kids.append(p_desc1_ref)
    
    # Description 2: words 160 to 167
    p_desc2 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_desc2_ref = pdf.make_indirect(p_desc2)
    p_desc2.K = process_content_block(words[160:168], p_desc2_ref, font_size=9.0)
    document_kids.append(p_desc2_ref)
    
    # Prepared By: words 168 to 170
    p_prep = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page.obj, P=doc_ref)
    p_prep_ref = pdf.make_indirect(p_prep)
    p_prep.K = process_content_block(words[168:171], p_prep_ref, font_size=9.0)
    document_kids.append(p_prep_ref)
    
    # 7. Render Footer as Artifact in content stream (completely excluded from logical tag tree)
    # File Path 1: words 171 to 182
    render_mcid(words[171:183], font_size=7.5, is_artifact=True)
    # File Path 2: words 183 to 185
    render_mcid(words[183:186], font_size=7.5, is_artifact=True)
    
    # Attach kids array to Document Root element
    doc_elem.K = pikepdf.Array(document_kids)
    
    # ParentTree construction (map MCIDs to their StructElem objects or Spans)
    parent_tree_nums = pikepdf.Array()
    parent_tree_nums.append(0) # Page index 0
    parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(page_struct_elems)))
    
    parent_tree = pikepdf.Dictionary(
        Nums=parent_tree_nums
    )
    
    # StructTreeRoot construction
    role_map = pikepdf.Dictionary()
    struct_tree_root = pikepdf.Dictionary(
        Type=pikepdf.Name.StructTreeRoot,
        RoleMap=role_map,
        K=doc_ref,
        ParentTree=pdf.make_indirect(parent_tree)
    )
    struct_tree_root_ref = pdf.make_indirect(struct_tree_root)
    doc_elem.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo dictionary
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Process page contents
    contents_bytes = b""
    if isinstance(page.obj.Contents, pikepdf.Array):
        for stream in page.obj.Contents:
            contents_bytes += stream.read_bytes()
    else:
        contents_bytes += page.obj.Contents.read_bytes()
        
    # Strip existing text layout operators (BT...ET)
    stripped_bytes = strip_text_objects(contents_bytes)
    
    # Join newly constructed marked content text streams
    new_stream_bytes = b"".join(stream_parts)
    
    # Replace content stream on the page
    page.obj.Contents = pdf.make_stream(stripped_bytes + b"\n" + new_stream_bytes)
    
    # Save the new tagged PDF
    pdf.save(output_path)
    print(f"Successfully generated tagged PDF: {output_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    tag_pdf()
