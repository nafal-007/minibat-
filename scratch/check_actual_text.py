import pikepdf
import sys

sys.stdout.reconfigure(encoding='utf-8')

def main():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    table_ref = doc_ref.K[0]
    
    print("Inspecting Table structure for ActualText and Alt...")
    
    alt_count = 0
    actual_text_count = 0
    span_count = 0
    
    def check_element(elem):
        nonlocal alt_count, actual_text_count, span_count
        tag = str(elem.get('/S', ''))
        
        if tag == '/Span':
            span_count += 1
            if '/Alt' in elem:
                alt_count += 1
                print(f"WARNING: Found Alt in Span: {elem.Alt}")
            if '/ActualText' in elem:
                actual_text_count += 1
                
        if '/K' in elem:
            k = elem.K
            if isinstance(k, pikepdf.Array):
                for kid in k:
                    if isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                        check_element(kid)
            elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                check_element(k)
                
    check_element(table_ref)
    
    print(f"Verification Results:")
    print(f"  Total Spans: {span_count}")
    print(f"  Spans with ActualText: {actual_text_count}")
    print(f"  Spans with Alt: {alt_count}")
    
    if alt_count == 0 and actual_text_count == span_count:
        print("SUCCESS: Every Span uses ActualText instead of Alt!")
    else:
        print("FAILURE: Mismatch in ActualText/Alt usage!")
        
    pdf.close()

if __name__ == '__main__':
    main()
