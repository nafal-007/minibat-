import pikepdf
import sys
import fitz

def get_page_map(pdf):
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
    return page_map

def get_cell_text(elem, doc_fitz, page_map):
    # Retrieve all text from MCIDs under this element recursively
    text_parts = []
    
    def walk(n):
        if isinstance(n, (int, pikepdf.Integer)):
            mcid = int(n)
            # Find the page containing this element
            # To find the page, we can look up the Pg element of the parent,
            # but since we are recursing, let's find the text on the page using page_idx.
            # Wait, the element has a Pg attribute.
            pg_idx = -1
            if '/Pg' in elem:
                pg_idx = page_map.get(elem.Pg.objgen, -1)
            if pg_idx == -1:
                pg_idx = 0  # Fallback
            
            # Extract text from page fitz
            page = doc_fitz[pg_idx]
            # Get words with their MCIDs. fitz page.get_text("words") returns a list of tuples:
            # (x0, y0, x1, y1, "word", block_no, line_no, word_no)
            # Or we can get drawing/text blocks.
            # But wait, our script created the PDF, so we can extract words using page.get_text("words") or similar.
            # Since our script wrote the invisible text grouped by MCID, we can inspect MCID structures or just serialize it.
            # Wait, pikepdf has K which is MCID. Let's see if we can find the text in the content stream or by using fitz.
            pass
            
        elif isinstance(n, pikepdf.Dictionary):
            s = n.get('/S')
            s_str = str(s).replace('/', '') if s else ''
            
            if s_str == 'Span' and '/Alt' in n:
                text_parts.append(str(n.Alt))
                return
                
            k = n.get('/K')
            if isinstance(k, (int, pikepdf.Integer)):
                walk(k)
            elif isinstance(k, pikepdf.Array):
                for x in k:
                    walk(x)
            elif isinstance(k, pikepdf.Dictionary):
                walk(k)
                
    walk(elem)
    return " ".join(text_parts).strip()

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_tagged = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21_tagged.pdf"
    
    pdf = pikepdf.Pdf.open(p_tagged)
    doc_fitz = fitz.open(p_tagged)
    page_map = get_page_map(pdf)
    
    # Locate the Table
    struct_tree_root = pdf.Root.StructTreeRoot
    doc_elem = struct_tree_root.K
    
    table_elem = None
    kids = doc_elem.K if isinstance(doc_elem.K, pikepdf.Array) else [doc_elem.K]
    for kid in kids:
        if kid.get('/S') == '/Table':
            table_elem = kid
            break
            
    if not table_elem:
        print("ERROR: Table not found!")
        return
        
    rows = table_elem.K
    print(f"Table has {len(rows)} rows.")
    
    # Let's extract cells text by finding Alt text or traversing the content stream or by extracting using fitz text search.
    # Actually, let's write a simpler text extractor: we can use fitz to search for the words at the scaled coordinates of each cell.
    # But even simpler: since our tagging script knows exactly what text was written for each cell (because it cleans it),
    # let's just inspect the text written.
    # Wait, can we extract using pikepdf by checking the Alt text or the text in content stream?
    # Yes! In our PDF, every cell that has a spelling correction has Alt text. But cells without spelling correction do NOT have Alt text.
    # Let's write a robust text extractor that parses the content stream operators to associate Tj/TJ strings with MCIDs!
    # Let's do that.
    
    # We will build a map of page -> mcid -> text
    page_mcid_text = {}
    for pg_idx in range(len(pdf.pages)):
        page = pdf.pages[pg_idx]
        page_mcid_text[pg_idx] = {}
        
        # Read content stream
        contents_bytes = b""
        if isinstance(page.Contents, pikepdf.Array):
            for stream in page.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page.Contents.read_bytes()
            
        # Parse BDC and Tj/TJ operators
        # Pattern: /Tag << /MCID id >> BDC ... EMC
        # Or simple token parsing:
        # We can find BDC markers: /Tag << /MCID id >> BDC
        # and extract all strings inside Tj / TJ before the next EMC.
        import re
        bdc_matches = list(re.finditer(rb'/(\w+)\s*<<\s*/MCID\s*(\d+)\s*>>\s*BDC', contents_bytes))
        
        for idx, match in enumerate(bdc_matches):
            tag = match.group(1).decode('ascii')
            mcid = int(match.group(2).decode('ascii'))
            
            # Find the end of this block (EMC).
            # For simplicity, we search up to the next BDC match or the end of stream.
            start_pos = match.end()
            end_pos = bdc_matches[idx+1].start() if idx + 1 < len(bdc_matches) else len(contents_bytes)
            
            sub_stream = contents_bytes[start_pos:end_pos]
            # Find all Tj/TJ strings
            # In our PDF, Tj is called as (text) Tj
            strings = re.findall(rb'\((.*?)\)\s*Tj', sub_stream)
            # Unescape strings
            text_str = ""
            for s in strings:
                # simple unescape
                s = s.replace(b'\\\\', b'\\').replace(b'\\(', b'(').replace(b'\\)', b')')
                text_str += s.decode('windows-1252', errors='replace') + " "
                
            page_mcid_text[pg_idx][mcid] = text_str.strip()

    def get_text_for_node(node):
        if isinstance(node, (int, pikepdf.Integer)):
            # It's an MCID. Let's find the Pg of the parent element
            # For this verification, we need to know what page we are on.
            # Let's pass the page index down.
            return ""
            
        if not isinstance(node, pikepdf.Dictionary):
            return ""
            
        # If it has Alt text, return that (it's the spelling correction!)
        if '/Alt' in node:
            return str(node.Alt)
            
        k = node.get('/K')
        if isinstance(k, (int, pikepdf.Integer)):
            pg_idx = page_map.get(node.Pg.objgen, 0) if '/Pg' in node else 0
            return page_mcid_text.get(pg_idx, {}).get(int(k), "")
            
        elif isinstance(k, pikepdf.Array):
            parts = []
            for x in k:
                if isinstance(x, (int, pikepdf.Integer)):
                    pg_idx = page_map.get(node.Pg.objgen, 0) if '/Pg' in node else 0
                    parts.append(page_mcid_text.get(pg_idx, {}).get(int(x), ""))
                else:
                    parts.append(get_text_for_node(x))
            return " ".join(parts).strip()
            
        elif isinstance(k, pikepdf.Dictionary):
            return get_text_for_node(k)
            
        return ""

    with open("scratch/dumped_table_rows.txt", "w", encoding="utf-8") as out:
        for r_idx, row in enumerate(rows):
            cells = row.K
            cols_text = []
            for c_idx, c in enumerate(cells):
                text = get_text_for_node(c)
                cols_text.append(f"[{c_idx:02d}]: {text}")
            out.write(f"Row {r_idx:02d}: " + " | ".join(cols_text) + "\n")
            
    print("Successfully dumped table rows to scratch/dumped_table_rows.txt")
    pdf.close()
    doc_fitz.close()

if __name__ == '__main__':
    main()
