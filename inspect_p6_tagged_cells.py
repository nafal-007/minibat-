import pikepdf
import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 6 pages_tagged.pdf"
    print(f"Opening {pdf_path}...")
    pdf = pikepdf.Pdf.open(pdf_path)
    doc_fitz = fitz.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("No StructTreeRoot found!")
        return
        
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    # We will map MCID to text on each page
    # Let's extract all words with their MCIDs or matching text
    # Since we added MCIDs to span tags in content stream, let's extract them
    # Wait, fitz can extract span information if we use page.get_text("dict")
    
    def get_mcid_to_text_map(page_idx):
        page_fitz = doc_fitz[page_idx]
        mcid_map = {}
        # get_text("dict") returns blocks, lines, spans
        text_dict = page_fitz.get_text("dict")
        for block in text_dict.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    # In fitz, does it extract the /MCID?
                    # Let's look if there is an MCID in the span or block or flags.
                    # Usually fitz doesn't expose MCID easily in get_text("dict") unless it's in structured text.
                    pass
        return mcid_map

    # Instead of fitz MCID mapping, let's resolve MCID using the page's parent tree
    # The parent tree maps PageIndex to an Array of StructElems (where index in array is MCID)
    parent_tree = root.ParentTree
    nums = parent_tree.Nums
    page_struct_arrays = {}
    for idx in range(0, len(nums), 2):
        p_idx = int(nums[idx])
        arr = nums[idx + 1]
        page_struct_arrays[p_idx] = arr

    # Let's write a recursive printer for StructElems
    def get_elem_text(elem, page_idx, words):
        mcids = []
        def collect_mcids(el):
            if '/K' in el:
                k = el.K
                if isinstance(k, pikepdf.Array):
                    for kid in k:
                        if isinstance(kid, (int, pikepdf.Integer)):
                            mcids.append(int(kid))
                        elif isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                            collect_mcids(kid)
                elif isinstance(k, (int, pikepdf.Integer)):
                    mcids.append(int(k))
                elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                    collect_mcids(k)
        collect_mcids(elem)
        
        page_pdf = pdf.pages[page_idx]
        cs = pikepdf.parse_content_stream(page_pdf)
        mcid_texts = {}
        curr_mcid = None
        for inst in cs:
            op = str(inst[1])
            operands = inst[0]
            if op == "BDC":
                if len(operands) >= 2 and str(operands[0]) == "/Span":
                    props = operands[1]
                    # Check if MCID or /MCID is in props
                    for k in props.keys():
                        if 'MCID' in str(k):
                            curr_mcid = int(props[k])
            elif op == "EMC":
                curr_mcid = None
            elif op in ("Tj", "TJ", "'", "\"") and curr_mcid is not None:
                txt = ""
                if op == "Tj":
                    txt = str(operands[0])
                elif op == "TJ":
                    txt = "".join(str(x) for x in operands[0] if isinstance(x, (pikepdf.String, pikepdf.Name)))
                if curr_mcid not in mcid_texts:
                    mcid_texts[curr_mcid] = []
                mcid_texts[curr_mcid].append(txt)
                
        combined_text = []
        for m in sorted(mcids):
            if m in mcid_texts:
                combined_text.append("".join(mcid_texts[m]))
        return " ".join(combined_text)

    # Let's traverse the kids under Document
    doc_kids = doc_ref.K
    for kid_idx, kid in enumerate(doc_kids):
        kid_type = str(kid.get('/S', ''))
        print(f"Kid {kid_idx}: Type={kid_type}")
        if kid_type == '/Table':
            # Let's inspect the rows and cells
            tr_list = kid.K
            print(f"  Table with {len(tr_list)} rows:")
            for r_idx, tr in enumerate(tr_list):
                cells_text = []
                cells = tr.K
                for c_idx, cell in enumerate(cells):
                    cell_type = str(cell.get('/S', ''))
                    # Resolve page index from Pg
                    pg_obj = cell.Pg
                    page_idx = -1
                    for p_num, p in enumerate(pdf.pages):
                        if p.obj == pg_obj:
                            page_idx = p_num
                            break
                    text = get_elem_text(cell, page_idx, None)
                    cells_text.append(f"{cell_type}[{text}]")
                print(f"    Row {r_idx}: " + "  ".join(cells_text))
        elif kid_type in ('/H2', '/P'):
            pg_obj = kid.Pg
            page_idx = -1
            for p_num, p in enumerate(pdf.pages):
                if p.obj == pg_obj:
                    page_idx = p_num
                    break
            text = get_elem_text(kid, page_idx, None)
            print(f"  Content: {text}")

    pdf.close()
    doc_fitz.close()

if __name__ == '__main__':
    main()
