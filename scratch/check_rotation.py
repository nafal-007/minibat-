import fitz

def main():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    doc = fitz.open(pdf_path)
    print(f"Page rotation: {doc[0].rotation}")
    doc.close()

if __name__ == '__main__':
    main()
