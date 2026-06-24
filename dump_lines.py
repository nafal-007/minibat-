import fitz
import sys

def main():
    doc = fitz.open(r"new pdf\21-36.pdf")
    with open("lines_dump.txt", "w", encoding="utf-8") as f:
        for i in range(16):
            words = doc[i].get_text("words")
            lines = []
            for w in words:
                added = False
                for line in lines:
                    if abs(w[0] - line[0][0]) < 1.0:
                        line.append(w)
                        added = True
                        break
                if not added:
                    lines.append([w])
            lines.sort(key=lambda line: line[0][0])
            f.write(f"--- Page {i} (grouped lines: {len(lines)}) ---\n")
            f.write("First 6 lines:\n")
            for j in range(min(6, len(lines))):
                line_str = " ".join(sorted(lines[j], key=lambda w: w[1], reverse=True)[k][4] for k in range(len(lines[j])))
                f.write(f"  Line {j}: {line_str}\n")
            f.write("Last 3 lines:\n")
            for j in range(max(0, len(lines)-3), len(lines)):
                line_str = " ".join(sorted(lines[j], key=lambda w: w[1], reverse=True)[k][4] for k in range(len(lines[j])))
                f.write(f"  Line {j}: {line_str}\n")
            f.write("\n")

if __name__ == '__main__':
    main()
