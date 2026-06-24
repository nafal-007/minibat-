import pikepdf
import os
import sys

def main():
    pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\stormwater_structure_dump.txt"
    
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return
        
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # Map page object references to page index
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
        
    # Map MCIDs to text for each page
    page_mcid_texts = {}
    for idx, page in enumerate(pdf.pages):
        mcid_texts = {}
        cs = pikepdf.parse_content_stream(page)
        curr_mcid = None
        for inst in cs:
            op = str(inst[1])
            operands = inst[0]
            if op == "BDC":
                props = operands[1]
                # Handles properties if dictionary
                if isinstance(props, pikepdf.Dictionary) and '/MCID' in props:
                    curr_mcid = int(props['/MCID'])
                elif isinstance(props, pikepdf.Name):
                    # Sometimes properties are listed in resource dictionary
                    pass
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
                combined_text.append(mcid_map[m])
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
                
                actual_text = elem.get('/ActualText')
                actual_str = f" [ActualText: {actual_text}]" if actual_text else ""
                
                colspan = ""
                if '/A' in elem:
                    attr = elem.A
                    if isinstance(attr, pikepdf.Dictionary) and '/ColSpan' in attr:
                        colspan = f" [ColSpan: {attr.ColSpan}]"
                
                k = elem.get('/K')
                k_desc = ""
                if isinstance(k, pikepdf.Integer):
                    k_desc = f" (MCID {k})"
                elif isinstance(k, pikepdf.Array):
                    k_desc = f" (Array with {len(k)} kids)"
                
                elem_text = get_elem_text(elem, pg_idx)
                text_str = f" | Text: {elem_text!r}" if elem_text else ""
                
                f.write(f"{prefix}<{s_str}>{alt_str}{actual_str}{colspan}{k_desc} Page {pg_idx}{text_str}\n")
                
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
