import pikepdf
import fitz
import json
import os
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return
        
    pdf = pikepdf.Pdf.open(pdf_path)
    doc_fitz = fitz.open(pdf_path)
    
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
        
    # Map MCID -> list of words on each page
    # A word from fitz is: (x0, y0, x1, y1, "text", block_no, line_no, word_no)
    # Since fitz doesn't give us MCIDs directly, we parse the content stream using pikepdf
    # to find the text operators inside each MCID, and match them with the words from fitz
    # by their sequence or characters.
    # Actually, let's map MCID to the exact list of words by matching the character sequence
    # and positions. Even simpler: let's extract the characters in order from the content stream
    # for each MCID, and group the fitz words into MCIDs by matching.
    
    page_mcids_words = {}
    
    for idx in range(len(pdf.pages)):
        page = pdf.pages[idx]
        page_fitz = doc_fitz[idx]
        words_fitz = page_fitz.get_text("words")
        
        # Parse content stream to get sequence of TJ/Tj operators with their MCIDs
        cs = pikepdf.parse_content_stream(page)
        curr_mcid = None
        mcid_op_texts = [] # List of (mcid, raw_text)
        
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
                mcid_op_texts.append((curr_mcid, txt))
                
        # Now we match the fitz words with the mcid_op_texts sequence
        # The character codes in mcid_op_texts are shifted by -29.
        # Let's decode them
        def decode_string(s):
            ords = [ord(c) for c in s]
            clean_ords = [o for o in ords if o != 0]
            return "".join(chr(o + 29) for o in clean_ords)
            
        mcid_decoded_texts = []
        for mcid, raw in mcid_op_texts:
            dec = decode_string(raw).strip()
            if dec:
                mcid_decoded_texts.append((mcid, dec))
                
        # Match words_fitz to mcid_decoded_texts
        # Since both are in document reading order, we can align them.
        words_by_mcid = {}
        fitz_ptr = 0
        
        for mcid, text in mcid_decoded_texts:
            # Find the words in words_fitz that match the text
            # A text block might consist of multiple words.
            # We match words until the combined text matches or we consume the correct text.
            matched_words = []
            accumulated = ""
            
            while fitz_ptr < len(words_fitz):
                w = words_fitz[fitz_ptr]
                w_text = w[4]
                
                # Check if adding this word matches or if it fits in the current MCID text
                # (allowing for some punctuation differences or spacing)
                # Let's clean both for a fuzzy check
                clean_accum = (accumulated + w_text).replace(" ", "").replace("|", "").replace("!", "").replace("[", "").replace("]", "")
                clean_target = text.replace(" ", "").replace("|", "").replace("!", "").replace("[", "").replace("]", "")
                
                # If the word is a noise/separator, we might consume it if it's close in Y
                matched_words.append({
                    "Text": w_text,
                    "X": w[0],
                    "Y": w[1],
                    "W": w[2] - w[0],
                    "H": w[3] - w[1]
                })
                accumulated += (" " if accumulated else "") + w_text
                fitz_ptr += 1
                
                if len(clean_accum) >= len(clean_target) or clean_target in clean_accum:
                    break
                    
            if mcid not in words_by_mcid:
                words_by_mcid[mcid] = []
            words_by_mcid[mcid].extend(matched_words)
            
        page_mcids_words[idx] = words_by_mcid
        print(f"Page {idx}: Mapped {len(words_by_mcid)} MCIDs to fitz words.")
        
    # Now traverse the structure tree and build a JSON structure
    if '/StructTreeRoot' not in pdf.Root:
        print("No StructTreeRoot in PDF")
        return
        
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    def serialize_elem(elem):
        if isinstance(elem, pikepdf.Array):
            return [serialize_elem(x) for x in elem]
        elif isinstance(elem, pikepdf.Dictionary):
            s = elem.get('/S')
            s_str = str(s).replace('/', '') if s else 'None'
            pg = elem.get('/Pg')
            pg_idx = page_map.get(pg.objgen, -1) if pg is not None else -1
            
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
                # Attach words
                result["Words"] = page_mcids_words.get(pg_idx, {}).get(mcid, [])
            elif isinstance(k, pikepdf.Array):
                result["Kids"] = [serialize_elem(x) for x in k]
            elif isinstance(k, pikepdf.Dictionary):
                result["Kids"] = [serialize_elem(k)]
            return result
        elif isinstance(elem, (int, pikepdf.Integer)):
            return int(elem)
            
    struct_json = serialize_elem(doc_ref)
    
    out_json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure.json"
    with open(out_json_path, 'w', encoding='utf-8') as f:
        json.dump(struct_json, f, indent=2, ensure_ascii=False)
        
    print(f"Serialized structure saved to {out_json_path}")
    
    pdf.close()
    doc_fitz.close()

if __name__ == '__main__':
    main()
