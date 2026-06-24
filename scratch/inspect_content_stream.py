import pikepdf

pdf = pikepdf.Pdf.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf")
contents = pdf.pages[0].Contents
if isinstance(contents, pikepdf.Array):
    stream_data = b"".join(s.read_bytes() for s in contents)
else:
    stream_data = contents.read_bytes()

# Find occurrences of Tj
lines = stream_data.decode('windows-1252', errors='replace').split('\n')
for line in lines:
    if 'Tj' in line or 'BDC' in line or 'EMC' in line:
        if any(w in line for w in ['John', 'Williams', 'Team', 'Matt', 'Orth', 'Patrick', 'Mercado', 'William', 'Payne', 'Robb', 'Liguori', 'Natasha', 'McDonald']):
            print(line)
pdf.close()
