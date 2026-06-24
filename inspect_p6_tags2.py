import pikepdf

def inspect_structure():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # Let's inspect the StructTreeRoot
    root = pdf.Root
    if '/StructTreeRoot' in root:
        tree = root.StructTreeRoot
        
        with open("struct_dump_utf8.txt", "w", encoding="utf-8") as f:
            f.write(f"StructTreeRoot keys: {list(tree.keys())}\n")
            
            # Helper to print struct elements recursively
            def print_elem(elem, indent=0):
                s = elem.get('/S')
                p_str = f"{' ' * indent}[{s}]"
                
                if '/Alt' in elem:
                    p_str += f" Alt='{elem.Alt}'"
                if '/K' in elem:
                    k = elem.K
                    if isinstance(k, pikepdf.Array):
                        f.write(p_str + f" (Array of {len(k)} kids)\n")
                        for kid in k:
                            if isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                                print_elem(kid, indent + 2)
                            else:
                                f.write(f"{' ' * (indent+2)}MCID: {kid}\n")
                    elif isinstance(k, pikepdf.Integer):
                        f.write(p_str + f" MCID: {k}\n")
                    elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                        f.write(p_str + " (Dict kid)\n")
                        print_elem(k, indent + 2)
                    else:
                        f.write(p_str + f" Unknown K: {k}\n")
                else:
                    f.write(p_str + " (No K)\n")
                    
            # Let's find Document root
            doc_elem = tree.K
            print_elem(doc_elem)
            
    pdf.close()

if __name__ == '__main__':
    inspect_structure()
