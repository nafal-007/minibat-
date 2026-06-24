import pikepdf

input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"

def get_contents_bytes(page_pdf):
    contents_bytes = b""
    if isinstance(page_pdf.obj.Contents, pikepdf.Array):
        for stream in page_pdf.obj.Contents:
            contents_bytes += stream.read_bytes()
    else:
        contents_bytes += page_pdf.obj.Contents.read_bytes()
    return contents_bytes

def strip_text_objects(contents_bytes):
    out = bytearray()
    i = 0
    n = len(contents_bytes)
    in_string = False
    in_hex = False
    in_text_object = False
    escape = False
    paren_depth = 0
    
    while i < n:
        b = contents_bytes[i:i+1]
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
            if not in_text_object:
                out.extend(b)
            i += 1
        elif in_hex:
            if b == b'>':
                in_hex = False
            if not in_text_object:
                out.extend(b)
            i += 1
        else:
            if b == b'(':
                in_string = True
                paren_depth = 1
                if not in_text_object:
                    out.extend(b)
                i += 1
            elif b == b'<' and i + 1 < n and contents_bytes[i+1:i+2] != b'<':
                in_hex = True
                if not in_text_object:
                    out.extend(b)
                i += 1
            elif b == b'B' and i + 1 < n and contents_bytes[i+1:i+2] == b'T':
                before_ok = (i == 0 or contents_bytes[i-1:i] in b' \t\r\n()<>[]{}/%')
                after_ok = (i + 2 == n or contents_bytes[i+2:i+3] in b' \t\r\n()<>[]{}/%')
                if before_ok and after_ok:
                    in_text_object = True
                    i += 2
                else:
                    if not in_text_object:
                        out.extend(b)
                    i += 1
            elif b == b'E' and i + 1 < n and contents_bytes[i+1:i+2] == b'T':
                before_ok = (i == 0 or contents_bytes[i-1:i] in b' \t\r\n()<>[]{}/%')
                after_ok = (i + 2 == n or contents_bytes[i+2:i+3] in b' \t\r\n()<>[]{}/%')
                if before_ok and after_ok:
                    in_text_object = False
                    i += 2
                else:
                    if not in_text_object:
                        out.extend(b)
                    i += 1
            else:
                if not in_text_object:
                    out.extend(b)
                i += 1
    return bytes(out)

def main():
    pdf = pikepdf.Pdf.open(input_path)
    contents_bytes = get_contents_bytes(pdf.pages[0])
    stripped_bytes = strip_text_objects(contents_bytes)
    
    idx = stripped_bytes.find(b"Suspect")
    if idx != -1:
        print("Found 'Suspect' at index:", idx)
        start = max(0, idx - 50)
        end = min(len(stripped_bytes), idx + 50)
        print("Bytes context:")
        print(stripped_bytes[start:end])
    else:
        print("Suspect not found!")
    pdf.close()

if __name__ == '__main__':
    main()
