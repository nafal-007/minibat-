import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 6 pages_tagged.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    for idx, kid in enumerate(doc_ref.K):
        kid_type = str(kid.get('/S', ''))
        if kid_type == '/Table':
            print(f"Kid {idx}: {kid_type}")
            for r_idx, tr in enumerate(kid.K):
                row_mcids = []
                for c_idx, cell in enumerate(tr.K):
                    mcids = []
                    if '/K' in cell:
                        k = cell.K
                        if isinstance(k, pikepdf.Array):
                            for x in k:
                                mcids.append(int(x))
                        elif isinstance(k, pikepdf.Integer):
                            mcids.append(int(k))
                    row_mcids.append(f"Col{c_idx}:{mcids}")
                print(f"  Row {r_idx}: " + "  ".join(row_mcids))
    pdf.close()

if __name__ == '__main__':
    main()
