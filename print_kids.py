import pikepdf

def main():
    pdf = pikepdf.Pdf.open(r"__pycache__\last 6 pages_tagged.pdf")
    doc_kids = pdf.Root.StructTreeRoot.K.K
    for idx, kid in enumerate(doc_kids):
        print(f"Kid {idx}: Type={kid.get('/S')}")
    pdf.close()

if __name__ == '__main__':
    main()
