import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    page = pdf.pages[0]
    cs = pikepdf.parse_content_stream(page)
    
    start = max(0, 449 - 15)
    end = min(len(cs), 449 + 15)
    
    for idx in range(start, end):
        inst = cs[idx]
        op = str(inst[1])
        operands = inst[0]
        # Decode any string in operands
        decoded_operands = []
        for x in operands:
            if isinstance(x, pikepdf.String):
                s = str(x)
                dec = "".join(chr(ord(c) + 29) for c in s if ord(c) != 0)
                decoded_operands.append(f"String({dec!r})")
            elif isinstance(x, pikepdf.Array):
                parts = []
                for val in x:
                    if isinstance(val, pikepdf.String):
                        dec = "".join(chr(ord(c) + 29) for c in str(val) if ord(c) != 0)
                        parts.append(f"String({dec!r})")
                    else:
                        parts.append(str(val))
                decoded_operands.append(f"Array({', '.join(parts)})")
            else:
                decoded_operands.append(str(x))
                
        print(f"Inst {idx:04d}: {op} with {decoded_operands}")
        
    pdf.close()

if __name__ == '__main__':
    main()
