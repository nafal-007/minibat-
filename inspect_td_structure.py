import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    root = pdf.Root.StructTreeRoot
    doc = root.K
    table1 = doc.K[1] # First Table element under Document (the first kid is P, second is Table 1)
    print("Table 1 type:", table1.get('/S'))
    
    tr0 = table1.K[0]
    print("Row 0 cells:")
    for i, cell in enumerate(tr0.K):
        print(f"  Cell {i}: S={cell.get('/S')}, K={cell.get('/K') if '/K' in cell else 'None'}")
        
    tr1 = table1.K[1]
    print("Row 1 cells:")
    for i, cell in enumerate(tr1.K):
        print(f"  Cell {i}: S={cell.get('/S')}, K={cell.get('/K') if '/K' in cell else 'None'}, keys={list(cell.keys())}")
        
    pdf.close()

if __name__ == '__main__':
    main()
