import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf = pikepdf.Pdf.open(r"__pycache__\last 6 pages_tagged.pdf")
    page = pdf.pages[0]
    cs = pikepdf.parse_content_stream(page)
    for i, inst in enumerate(cs[:100]):
        print(f"{i:03d}: Operands={inst[0]}, Operator={inst[1]}")
    pdf.close()

if __name__ == '__main__':
    main()
