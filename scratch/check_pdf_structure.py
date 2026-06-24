import pikepdf

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
pdf = pikepdf.Pdf.open(pdf_path)

if '/StructTreeRoot' in pdf.Root:
    print("StructTreeRoot exists!")
    root = pdf.Root.StructTreeRoot
    print("Keys in StructTreeRoot:", list(root.keys()))
    if '/K' in root:
        print("Root kids class:", root.K.__class__.__name__)
        print("Root kids content:", repr(root.K)[:500])
else:
    print("No StructTreeRoot found. The PDF is untagged.")

pdf.close()
