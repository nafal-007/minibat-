import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    page = pdf.pages[0]
    cs = pikepdf.parse_content_stream(page)
    curr_mcid = None
    for idx, inst in enumerate(cs):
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
        elif op in ("Tj", "TJ", "'", "\""):
            # Check if operands contains text
            text_part = ""
            if op == "Tj":
                text_part = str(operands[0])
            elif op == "TJ":
                text_part = "".join(str(x) for x in operands[0] if isinstance(x, (pikepdf.String, pikepdf.Name)))
            
            # Let's see if Darnel is in it
            # Shift it by +29
            decoded = "".join(chr(ord(c) + 29) for c in text_part if ord(c) != 0)
            if "Darnel" in decoded or "M»chn" in decoded or "Daniel" in decoded or "Mischin" in decoded:
                print(f"Found at instruction {idx}: op={op}, MCID={curr_mcid}, Decoded={decoded!r}")
                
    pdf.close()

if __name__ == '__main__':
    main()
