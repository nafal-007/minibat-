import pikepdf
import sys
import os

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_decoded_clean.txt"
    
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return
        
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # Map page object references to page index
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
        
    # Pre-parse content streams for each page to map MCIDs to text
    page_mcid_texts = {}
    for idx, page in enumerate(pdf.pages):
        mcid_texts = {}
        cs = pikepdf.parse_content_stream(page)
        curr_mcid = None
        for inst in cs:
            op = str(inst[1])
            operands = inst[0]
            if op == "BDC":
                if len(operands) >= 2 and isinstance(operands[1], pikepdf.Dictionary):
                    props = operands[1]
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
                    parts = []
                    for x in operands[0]:
                        if isinstance(x, (pikepdf.String, pikepdf.Name)):
                            parts.append(str(x))
                    txt = "".join(parts)
                if curr_mcid not in mcid_texts:
                    mcid_texts[curr_mcid] = []
                mcid_texts[curr_mcid].append(txt)
        
        page_mcid_texts[idx] = {m: "".join(parts) for m, parts in mcid_texts.items()}
        
    def decode_string(s):
        ords = [ord(c) for c in s]
        clean_ords = [o for o in ords if o != 0]
        return "".join(chr(o + 29) for o in clean_ords)

    def get_elem_text(elem, page_idx):
        mcids = []
        def collect_mcids(el):
            if isinstance(el, pikepdf.Array):
                for kid in el:
                    collect_mcids(kid)
            elif isinstance(el, pikepdf.Dictionary):
                if '/K' in el:
                    collect_mcids(el.K)
            elif isinstance(el, (int, pikepdf.Integer)):
                mcids.append(int(el))
        collect_mcids(elem)
        
        combined_text = []
        mcid_map = page_mcid_texts.get(page_idx, {})
        for m in sorted(mcids):
            if m in mcid_map:
                combined_text.append(decode_string(mcid_map[m]))
        return " ".join(combined_text)

    if '/StructTreeRoot' not in pdf.Root:
        print("StructTreeRoot not found!")
        return
        
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    with open(output_path, 'w', encoding='utf-8') as f:
        def dump_elem(elem, indent=0):
            prefix = "  " * indent
            if isinstance(elem, pikepdf.Array):
                for x in elem:
                    dump_elem(x, indent)
            elif isinstance(elem, pikepdf.Dictionary):
                s = elem.get('/S')
                s_str = str(s).replace('/', '') if s else 'None'
                pg = elem.get('/Pg')
                pg_idx = page_map.get(pg.objgen, -1) if pg is not None else -1
                
                alt = elem.get('/Alt')
                alt_str = f" [Alt: {alt}]" if alt else ""
                colspan = ""
                if '/A' in elem:
                    attr = elem.A
                    if '/ColSpan' in attr:
                        colspan = f" [ColSpan: {attr.ColSpan}]"
                
                k = elem.get('/K')
                k_desc = ""
                if isinstance(k, pikepdf.Integer):
                    k_desc = f" (MCID {k})"
                elif isinstance(k, pikepdf.Array):
                    k_desc = f" (Array with {len(k)} kids)"
                
                elem_text = get_elem_text(elem, pg_idx)
                text_str = f" | Text: {elem_text!r}" if elem_text else ""
                
                f.write(f"{prefix}<{s_str}>{alt_str}{colspan}{k_desc} Page {pg_idx}{text_str}\n")
                
                if '/K' in elem:
                    if not isinstance(elem.K, pikepdf.Integer):
                        dump_elem(elem.K, indent + 1)
            elif isinstance(elem, pikepdf.Integer):
                f.write(f"{prefix}MCID {elem}\n")
                
        dump_elem(doc_ref)
        
    print(f"Structure tree dumped to {output_path}")
    pdf.close()

if __name__ == '__main__':
    main()
