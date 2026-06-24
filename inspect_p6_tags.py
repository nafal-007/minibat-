import pikepdf

def inspect_structure():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # Let's inspect the StructTreeRoot
    root = pdf.Root
    if '/StructTreeRoot' in root:
        tree = root.StructTreeRoot
        print("StructTreeRoot keys:", list(tree.keys()))
        
        # Helper to print struct elements recursively
        def print_elem(elem, indent=0):
            s = elem.get('/S')
            p_str = f"{' ' * indent}[{s}]"
            
            if '/Alt' in elem:
                p_str += f" Alt='{elem.Alt}'"
            if '/K' in elem:
                k = elem.K
                if isinstance(k, pikepdf.Array):
                    print(p_str + f" (Array of {len(k)} kids)")
                    for kid in k:
                        if isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                            print_elem(kid, indent + 2)
                        else:
                            print(f"{' ' * (indent+2)}MCID: {kid}")
                elif isinstance(k, pikepdf.Integer):
                    print(p_str + f" MCID: {k}")
                elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                    print(p_str + " (Dict kid)")
                    print_elem(k, indent + 2)
                else:
                    print(p_str + f" Unknown K: {k}")
            else:
                print(p_str + " (No K)")
                
        # Let's find Document root
        doc_elem = tree.K
        print_elem(doc_elem)
        
    pdf.close()

if __name__ == '__main__':
    inspect_structure()
