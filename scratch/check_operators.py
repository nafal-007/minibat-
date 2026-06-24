import pikepdf
import sys

sys.stdout.reconfigure(encoding='utf-8')

def count_operators(stream_bytes):
    out = bytearray()
    i = 0
    n = len(stream_bytes)
    in_string = False
    in_hex = False
    escape = False
    paren_depth = 0
    
    while i < n:
        b = stream_bytes[i:i+1]
        if in_string:
            if escape:
                escape = False
            elif b == b'\\':
                escape = True
            elif b == b'(':
                paren_depth += 1
            elif b == b')':
                paren_depth -= 1
                if paren_depth == 0:
                    in_string = False
            i += 1
        elif in_hex:
            if b == b'>':
                in_hex = False
            i += 1
        else:
            if b == b'(':
                in_string = True
                paren_depth = 1
                i += 1
            elif b == b'<' and i + 1 < n and stream_bytes[i+1:i+2] != b'<':
                in_hex = True
                i += 1
            else:
                out.extend(b)
                i += 1
                
    text = out.decode('windows-1252', errors='replace')
    
    bdc_count = 0
    bmc_count = 0
    emc_count = 0
    
    tokens = text.split()
    balance = []
    
    for idx, tok in enumerate(tokens):
        if tok == 'BDC':
            bdc_count += 1
            tag = tokens[idx-1] if idx > 0 else 'N/A'
            balance.append(('BDC', tag, idx))
        elif tok == 'BMC':
            bmc_count += 1
            tag = tokens[idx-1] if idx > 0 else 'N/A'
            balance.append(('BMC', tag, idx))
        elif tok == 'EMC':
            emc_count += 1
            if balance:
                balance.pop()
            else:
                balance.append(('EMC_EXTRA', 'N/A', idx))
                
    return bdc_count, bmc_count, emc_count, balance

def get_contents_bytes(page_pdf):
    contents_bytes = b""
    if isinstance(page_pdf.obj.Contents, pikepdf.Array):
        for stream in page_pdf.obj.Contents:
            contents_bytes += stream.read_bytes()
    else:
        contents_bytes += page_pdf.obj.Contents.read_bytes()
    return contents_bytes

def main():
    tagged_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
    
    print("=== Tagged PDF content stream balance ===")
    pdf = pikepdf.Pdf.open(tagged_path)
    contents = get_contents_bytes(pdf.pages[0])
    bdc, bmc, emc, bal = count_operators(contents)
    print(f"BDC={bdc}, BMC={bmc}, EMC={emc}")
    print(f"Unbalanced operators stack: {bal}")
    pdf.close()

if __name__ == '__main__':
    main()
