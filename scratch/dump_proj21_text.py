import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    doc = fitz.open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf")
    with open("scratch/proj21_native_text.txt", "w", encoding="utf-8") as out:
        for idx in range(len(doc)):
            out.write(f"\n--- PAGE {idx} ---\n")
            page = doc[idx]
            out.write("--- Text blocks ---\n")
            blocks = page.get_text("blocks")
            for b in blocks:
                out.write(f"Block: x0={b[0]:.2f}, y0={b[1]:.2f}, x1={b[2]:.2f}, y1={b[3]:.2f}\n")
                out.write(f"{b[4]}\n")
    print("Native text written to scratch/proj21_native_text.txt")
    doc.close()

if __name__ == '__main__':
    main()
