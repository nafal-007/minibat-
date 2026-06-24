import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf = pikepdf.Pdf.open(r"__pycache__\last 6 pages_tagged.pdf")
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    doc_kids = doc_ref.K
    table1 = doc_kids[1]

    def get_elem_text(elem, page_idx):
        mcids = []
        def collect_mcids(el):
            if '/K' in el:
                k = el.K
                if isinstance(k, pikepdf.Array):
                    for kid in k:
                        if isinstance(kid, (int, pikepdf.Integer)):
                            mcids.append(int(kid))
                        elif isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                            collect_mcids(kid)
                elif isinstance(k, (int, pikepdf.Integer)):
                    mcids.append(int(k))
                elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                    collect_mcids(k)
        collect_mcids(elem)
        
        page_pdf = pdf.pages[page_idx]
        cs = pikepdf.parse_content_stream(page_pdf)
        mcid_texts = {}
        curr_mcid = None
        for inst in cs:
            op = str(inst[1])
            operands = inst[0]
            if op == 'BDC':
                if len(operands) >= 2 and str(operands[0]) == '/Span':
                    props = operands[1]
                    for k in props.keys():
                        if 'MCID' in str(k):
                            curr_mcid = int(props[k])
            elif op == 'EMC':
                curr_mcid = None
            elif op in ('Tj', 'TJ', "'", '"') and curr_mcid is not None:
                txt = ''
                if op == 'Tj':
                    txt = str(operands[0])
                elif op == 'TJ':
                    txt = ''.join(str(x) for x in operands[0] if isinstance(x, (pikepdf.String, pikepdf.Name)))
                if curr_mcid not in mcid_texts:
                    mcid_texts[curr_mcid] = []
                mcid_texts[curr_mcid].append(txt)
                
        combined_text = []
        for m in sorted(mcids):
            if m in mcid_texts:
                combined_text.append("".join(mcid_texts[m]))
        return " ".join(combined_text)

    for r_idx, tr in enumerate(table1.K):
        cells_text = []
        for c_idx, cell in enumerate(tr.K):
            text = get_elem_text(cell, 0)
            cells_text.append(f"[{text}]")
        print(f"Row {r_idx}: " + " ".join(cells_text))
    pdf.close()

if __name__ == '__main__':
    main()
