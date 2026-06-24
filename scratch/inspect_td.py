import pikepdf

def main():
    pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Stormwater_Master_Plan_1993-2_Part7_tagged.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    doc_kids = doc_ref.K
    
    # Let's inspect Doc[151]
    table = doc_kids[151]
    print(f"Table type: {table.get('/S')}")
    print(f"Table kids: {len(table.K)}")
    
    # Let's inspect TR index 5
    tr = table.K[5]
    print(f"  TR type: {tr.get('/S')}")
    print(f"  TR kids count: {len(tr.K)}")
    for i, td in enumerate(tr.K):
        print(f"    TD {i}: type={td.get('/S')}, K={repr(td.get('/K'))}, P={repr(td.get('/P'))}")
        
    pdf.close()

if __name__ == '__main__':
    main()
