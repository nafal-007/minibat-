import pikepdf
import json
import os
import sys

def decode_string(s):
    ords = [ord(c) for c in s]
    clean_ords = [o for o in ords if o != 0]
    return "".join(chr(o + 29) for o in clean_ords)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return
        
    pdf = pikepdf.Pdf.open(pdf_path)
    
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
        
    # Extract MCID -> list of words from content stream directly
    page_mcids_words = {}
    for idx, page in enumerate(pdf.pages):
        page_h = float(page.MediaBox[3] - page.MediaBox[1])
        mcid_words = {}
        cs = pikepdf.parse_content_stream(page)
        
        curr_mcid = None
        curr_x = 0.0
        curr_y = 0.0
        curr_font_size = 10.0
        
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
            elif op == "Tf":
                curr_font_size = float(operands[1])
            elif op == "Tm":
                curr_x = float(operands[4])
                curr_y = float(operands[5])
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
                    
                decoded = decode_string(txt)
                y_top = page_h - curr_y - curr_font_size
                
                if curr_mcid not in mcid_words:
                    mcid_words[curr_mcid] = []
                    
                mcid_words[curr_mcid].append({
                    "Text": decoded,
                    "X": curr_x,
                    "Y": y_top,
                    "W": len(decoded) * curr_font_size * 0.5, # rough width
                    "H": curr_font_size
                })
                
        page_mcids_words[idx] = mcid_words
        print(f"Page {idx}: Extracted {len(mcid_words)} MCIDs from stream.")
        
    # Serialize structure tree
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    def serialize_elem(elem, pg_idx_context=-1):
        if isinstance(elem, pikepdf.Array):
            return [serialize_elem(x, pg_idx_context) for x in elem]
        elif isinstance(elem, pikepdf.Dictionary):
            s = elem.get('/S')
            s_str = str(s).replace('/', '') if s else 'None'
            pg = elem.get('/Pg')
            pg_idx = page_map.get(pg.objgen, pg_idx_context) if pg is not None else pg_idx_context
            
            result = {
                "Type": s_str,
                "Page": pg_idx
            }
            
            alt = elem.get('/Alt')
            if alt is not None:
                result["Alt"] = str(alt)
                
            if '/A' in elem:
                attr = elem.A
                if '/ColSpan' in attr:
                    result["ColSpan"] = int(attr.ColSpan)
                if '/RowSpan' in attr:
                    result["RowSpan"] = int(attr.RowSpan)
                    
            k = elem.get('/K')
            if isinstance(k, (int, pikepdf.Integer)):
                mcid = int(k)
                result["MCID"] = mcid
                result["Words"] = page_mcids_words.get(pg_idx, {}).get(mcid, [])
            elif isinstance(k, pikepdf.Array):
                result["Kids"] = []
                for x in k:
                    if isinstance(x, (int, pikepdf.Integer)):
                        result["Kids"].append({
                            "Type": "MCR",
                            "Page": pg_idx,
                            "MCID": int(x),
                            "Words": page_mcids_words.get(pg_idx, {}).get(int(x), [])
                        })
                    else:
                        result["Kids"].append(serialize_elem(x, pg_idx))
            elif isinstance(k, pikepdf.Dictionary):
                result["Kids"] = [serialize_elem(k, pg_idx)]
            return result
        elif isinstance(elem, (int, pikepdf.Integer)):
            mcid = int(elem)
            return {
                "Type": "MCR",
                "Page": pg_idx_context,
                "MCID": mcid,
                "Words": page_mcids_words.get(pg_idx_context, {}).get(mcid, [])
            }
            
    struct_json = serialize_elem(doc_ref)
    
    out_json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    with open(out_json_path, 'w', encoding='utf-8') as f:
        json.dump(struct_json, f, indent=2, ensure_ascii=False)
        
    print(f"Perfect structure saved to {out_json_path}")
    pdf.close()

if __name__ == '__main__':
    main()
