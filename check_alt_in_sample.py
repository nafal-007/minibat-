import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("No StructTreeRoot")
        return
        
    root = pdf.Root.StructTreeRoot
    
    alts_found = []
    
    def traverse(elem):
        if isinstance(elem, pikepdf.Array):
            for x in elem:
                traverse(x)
        elif isinstance(elem, pikepdf.Dictionary):
            if '/Alt' in elem:
                alts_found.append((str(elem.get('/S', 'Unknown')), str(elem.Alt)))
            if '/K' in elem:
                traverse(elem.K)
                
    traverse(root.K)
    print(f"Found {len(alts_found)} /Alt attributes:")
    for tag, alt in alts_found:
        print(f"Tag {tag}: Alt={alt}")
        
    pdf.close()

if __name__ == '__main__':
    main()
