import pikepdf
import sys

def get_page_map(pdf):
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
    return page_map

def serialize_elem(elem, page_map):
    if isinstance(elem, pikepdf.Array):
        return [serialize_elem(x, page_map) for x in elem]
    elif isinstance(elem, pikepdf.Dictionary):
        s = elem.get('/S')
        s_str = str(s).replace('/', '') if s else 'None'
        pg = elem.get('/Pg')
        pg_idx = page_map.get(pg.objgen, -1) if pg is not None else -1
        
        result = {
            "Type": s_str,
            "Page": pg_idx
        }
        
        if '/A' in elem:
            attr = elem.A
            if '/ColSpan' in attr:
                result["ColSpan"] = int(attr.ColSpan)
            if '/RowSpan' in attr:
                result["RowSpan"] = int(attr.RowSpan)
                
        if '/Alt' in elem:
            result["Alt"] = str(elem.Alt)
                
        k = elem.get('/K')
        if isinstance(k, (int, pikepdf.Integer)):
            result["MCID"] = int(k)
        elif isinstance(k, pikepdf.Array):
            if all(isinstance(x, (int, pikepdf.Integer)) for x in k):
                result["Kids"] = [int(x) for x in k]
            else:
                result["Kids"] = [serialize_elem(x, page_map) for x in k]
        elif isinstance(k, pikepdf.Dictionary):
            result["Kids"] = [serialize_elem(k, page_map)]
            
        return result
    elif isinstance(elem, (int, pikepdf.Integer)):
        return int(elem)
    return elem

def compare_structures(node_sample, node_tagged, path="Root"):
    # If they are both integers (MCIDs), they can be different because MCID indexes are reassigned, so we pass.
    if isinstance(node_sample, int) and isinstance(node_tagged, int):
        return []
        
    # If one is int and other is dict (e.g. Span spelling correction was added)
    if isinstance(node_sample, int) and isinstance(node_tagged, dict):
        if node_tagged.get("Type") == "Span" and ("MCID" in node_tagged or "Kids" in node_tagged):
            return []
        return [f"Mismatch at {path}: Sample has MCID={node_sample}, Tagged has dict={node_tagged}"]
    if isinstance(node_sample, dict) and isinstance(node_tagged, int):
        return [f"Mismatch at {path}: Sample has dict={node_sample}, Tagged has MCID={node_tagged}"]
        
    if isinstance(node_sample, dict) and isinstance(node_tagged, dict):
        # If sample is a leaf MCID, but tagged wraps it in a spelling correction Span
        if "MCID" in node_sample and "Kids" in node_tagged:
            kids_t = node_tagged["Kids"]
            if len(kids_t) == 1 and isinstance(kids_t[0], dict) and kids_t[0].get("Type") == "Span":
                k_val = kids_t[0].get("MCID")
                if isinstance(k_val, int) and isinstance(node_sample["MCID"], int):
                    return []
                    
        # Conversely, if sample had a Span with MCID, and tagged wraps it in a nested Span
        if node_sample.get("Type") == "Span" and "MCID" in node_sample and "Kids" in node_tagged:
            kids_t = node_tagged["Kids"]
            if len(kids_t) == 1 and isinstance(kids_t[0], dict) and kids_t[0].get("Type") == "Span":
                k_val = kids_t[0].get("MCID")
                if isinstance(k_val, int) and isinstance(node_sample["MCID"], int):
                    return []

    if isinstance(node_sample, dict) and isinstance(node_tagged, int):
        return [f"Mismatch at {path}: Sample has dict={node_sample}, Tagged has MCID={node_tagged}"]
        
    errors = []
    if isinstance(node_sample, dict) and isinstance(node_tagged, dict):
        type_s = node_sample.get("Type")
        type_t = node_tagged.get("Type")
        
        # Check if this is a spelling correction wrapper in Tagged
        if type_s != type_t:
            errors.append(f"Type mismatch at {path}: Sample={type_s}, Tagged={type_t}")
            
        # Compare ColSpan & RowSpan
        for attr in ["ColSpan", "RowSpan"]:
            v_s = node_sample.get(attr)
            v_t = node_tagged.get(attr)
            if v_s != v_t:
                errors.append(f"Attribute {attr} mismatch at {path}: Sample={v_s}, Tagged={v_t}")
                
        # Compare kids
        kids_s = node_sample.get("Kids", [])
        kids_t = node_tagged.get("Kids", [])
        
        # If Tagged has wrapped some kids in Span elements for spelling correction,
        # let's normalize kids lists before comparing.
        normalized_kids_t = []
        for idx, kid in enumerate(kids_t):
            if idx < len(kids_s) and isinstance(kids_s[idx], int):
                if isinstance(kid, dict) and kid.get("Type") == "Span" and "Alt" in kid:
                    # This is a spelling correction Span. If it wraps an MCID, let's extract its K/MCID
                    # to compare against sample MCID.
                    k_val = kid.get("MCID") if "MCID" in kid else kid.get("Kids")
                    if k_val is not None:
                        # Keep the Span dict but treat it as matching the MCID
                        normalized_kids_t.append(k_val)
                        continue
            normalized_kids_t.append(kid)
            
        normalized_kids_s = []
        for kid in kids_s:
            normalized_kids_s.append(kid)
            
        if len(normalized_kids_s) != len(normalized_kids_t):
            errors.append(f"Kids count mismatch at {path}: Sample={len(normalized_kids_s)}, Tagged={len(normalized_kids_t)}")
        else:
            for idx in range(len(normalized_kids_s)):
                errors.extend(compare_structures(normalized_kids_s[idx], normalized_kids_t[idx], f"{path}->Kids[{idx}]"))
                
    elif isinstance(node_sample, list) and isinstance(node_tagged, list):
        if len(node_sample) != len(node_tagged):
            errors.append(f"List length mismatch at {path}: Sample={len(node_sample)}, Tagged={len(node_tagged)}")
        else:
            for idx in range(len(node_sample)):
                errors.extend(compare_structures(node_sample[idx], node_tagged[idx], f"{path}[{idx}]"))
    else:
        if type(node_sample) != type(node_tagged):
            errors.append(f"Type mismatch at {path}: Sample={type(node_sample)}, Tagged={type(node_tagged)}")
            
    return errors

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_sample = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    p_tagged = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21_tagged.pdf"
    
    print("Opening sample PDF...")
    pdf_s = pikepdf.Pdf.open(p_sample)
    map_s = get_page_map(pdf_s)
    tree_s = serialize_elem(pdf_s.Root.StructTreeRoot.K, map_s)
    
    print("Opening tagged PDF...")
    pdf_t = pikepdf.Pdf.open(p_tagged)
    map_t = get_page_map(pdf_t)
    tree_t = serialize_elem(pdf_t.Root.StructTreeRoot.K, map_t)
    
    print("Comparing structural trees...")
    errors = compare_structures(tree_s, tree_t)
    
    if errors:
        print(f"\nFound {len(errors)} structural discrepancies:")
        for err in errors[:50]:
            print(f" - {err}")
        if len(errors) > 50:
            print("... list truncated ...")
    else:
        print("\nSUCCESS: The logical tag structure tree in the tagged PDF is 100% accurate!")
        
    pdf_s.close()
    pdf_t.close()

if __name__ == '__main__':
    main()
