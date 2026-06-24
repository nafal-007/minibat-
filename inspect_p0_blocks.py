import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 6 pages.pdf"
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    print("=== Text blocks on page 0 ===")
    blocks = page.get_text("blocks")
    for b in sorted(blocks, key=lambda b: (b[1], b[0])):
        print(f"Bbox: ({b[0]:.2f}, {b[1]:.2f}, {b[2]:.2f}, {b[3]:.2f}) | Text:\n{b[4]}\n---")
        
    doc.close()

if __name__ == '__main__':
    main()
