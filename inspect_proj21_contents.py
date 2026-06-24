import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    page = pdf.pages[0]
    print("=== Page 0 Objects ===")
    print("Resources keys:", list(page.obj.Resources.keys()) if '/Resources' in page.obj else "None")
    if '/XObject' in page.obj.Resources:
        print("XObject keys:", list(page.obj.Resources.XObject.keys()))
        for k, v in page.obj.Resources.XObject.items():
            print(f"  {k}: Subtype={v.Subtype if '/Subtype' in v else 'None'}, size={len(v.read_bytes()) if hasattr(v, 'read_bytes') else 'N/A'}")
            
    print("Contents size:", len(page.obj.Contents.read_bytes()) if isinstance(page.obj.Contents, pikepdf.Stream) else "Array")
    pdf.close()

if __name__ == '__main__':
    main()
