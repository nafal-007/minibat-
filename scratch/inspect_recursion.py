import pikepdf

def main():
    pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Stormwater_Master_Plan_1993-2_Part7_tagged.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    doc_kids = doc_ref.K
    
    visited = set()
    
    def traverse(elem, path=""):
        if not isinstance(elem, pikepdf.Dictionary):
            return
        
        elem_id = id(elem)
        # We can also check by object number if indirect
        obj_repr = repr(elem)
        if elem.is_indirect:
            obj_repr = f"Obj({elem.objgen})"
            
        elem_type = str(elem.get('/S', ''))
        current_path = f"{path} -> {elem_type}({obj_repr})"
        
        if obj_repr in visited:
            print(f"CYCLE DETECTED: {current_path}")
            return
            
        if elem.is_indirect:
            visited.add(obj_repr)
            
        if '/K' in elem:
            kids = elem.K
            if isinstance(kids, pikepdf.Array):
                for i, kid in enumerate(kids):
                    traverse(kid, f"{current_path}[{i}]")
            else:
                traverse(kids, current_path)
                
        if elem.is_indirect:
            visited.remove(obj_repr)

    for i, kid in enumerate(doc_kids):
        traverse(kid, f"Doc[{i}]")

if __name__ == '__main__':
    main()
