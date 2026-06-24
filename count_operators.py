import pikepdf
from collections import Counter

def main():
    pdf = pikepdf.Pdf.open(r"__pycache__\last 6 pages.pdf")
    ops = Counter()
    for idx, page in enumerate(pdf.pages):
        cs = pikepdf.parse_content_stream(page)
        for inst in cs:
            op = str(inst[1])
            ops[op] += 1
    print("Operator counts:")
    for op, count in ops.most_common():
        print(f"  {op}: {count}")
    pdf.close()

if __name__ == '__main__':
    main()
