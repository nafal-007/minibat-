import pikepdf
import sys

def decode_string(s):
    ords = [ord(c) for c in s]
    clean_ords = [o for o in ords if o != 0]
    return "".join(chr(o + 29) for o in clean_ords)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    for idx, page in enumerate(pdf.pages):
        print(f"=== Page {idx} ===")
        mcid_texts = {}
        cs = pikepdf.parse_content_stream(page)
        curr_mcid = None
        for inst in cs:
            op = str(inst[1])
            operands = inst[0]
            if op == "BDC":
                if len(operands) >= 2 and str(operands[0]) == "/Span":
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
                
        for m in sorted(mcid_texts.keys()):
            raw = "".join(mcid_texts[m])
            decoded = decode_string(raw)
            print(f"MCID {m:02d}: Raw={raw!r} | Decoded={decoded!r}")
            
    pdf.close()

if __name__ == '__main__':
    main()
