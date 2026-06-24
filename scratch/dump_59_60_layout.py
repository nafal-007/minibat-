import fitz

def main():
    doc = fitz.open(r"new pdf\59-60.pdf")
    for p_idx in range(len(doc)):
        page = doc[p_idx]
        words = page.get_text("words")
        
        # Group words by visual row (which is portrait x coordinate)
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
        print(f"=== Page {p_idx} has {len(lines)} X-grouped lines ===")
        for line_idx, line in enumerate(lines):
            line.sort(key=lambda w: w[1], reverse=True)
            text = " ".join([w[4] for w in line])
            # Print index, visual coordinate x, and text
            print(f"  {line_idx:03d} (x={line[0][0]:.2f}): {text}")
        print()
    doc.close()

if __name__ == '__main__':
    main()
