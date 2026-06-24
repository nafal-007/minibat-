import pikepdf
import sys

def get_page_map(pdf):
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
    return page_map

def serialize_elem(elem, page_map, alts, path="Root"):
    if isinstance(elem, pikepdf.Array):
        for idx, x in enumerate(elem):
            serialize_elem(x, page_map, alts, f"{path}[{idx}]")
    elif isinstance(elem, pikepdf.Dictionary):
        s = elem.get('/S')
        s_str = str(s).replace('/', '') if s else 'None'
        
        if '/Alt' in elem:
            alts.append((path, s_str, str(elem.Alt)))
            
        k = elem.get('/K')
        if isinstance(k, pikepdf.Array):
            for idx, x in enumerate(k):
                serialize_elem(x, page_map, alts, f"{path} -> {s_str}[{idx}]")
        elif isinstance(k, pikepdf.Dictionary):
            serialize_elem(k, page_map, alts, f"{path} -> {s_str}")

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_tagged = r"new pdf/proj 21_tagged.pdf"
    
    pdf = pikepdf.Pdf.open(p_tagged)
    page_map = get_page_map(pdf)
    alts = []
    
    struct_tree_root = pdf.Root.StructTreeRoot
    serialize_elem(struct_tree_root.K, page_map, alts)
    
    print(f"Total Alt tags found in generated PDF: {len(alts)}")
    for p, s_type, a in alts[:50]:
        print(f"  {p} ({s_type}) -> Alt: {repr(a)}")
    if len(alts) > 50:
        print("... truncated ...")
    pdf.close()

if __name__ == '__main__':
    main()
