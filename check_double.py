import fitz
import pikepdf

def check_double():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf"
    doc = fitz.open(pdf_path)
    print("Page 0 Rect:", doc[0].rect)
    print("Page 1 Rect:", doc[1].rect)
    
    # Check if there are other text layers
    # Print the native text of Page 0 and Page 1
    with open("complex_raw_text.txt", "w", encoding="utf-8") as f:
        f.write("=== PAGE 0 ===\n")
        f.write(doc[0].get_text("text"))
        f.write("\n=== PAGE 1 ===\n")
        f.write(doc[1].get_text("text"))
        
    doc.close()

check_double()
