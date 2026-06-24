import fitz

def main():
    doc = fitz.open(r"new pdf\59-60.pdf")
    for p_idx in range(len(doc)):
        page = doc[p_idx]
        words = page.get_text("words")
        print(f"=== Page {p_idx} ===")
        # Print words that are very close in coordinates
        seen = {}
        duplicates = []
        for w in words:
            coord = (round(w[0], 2), round(w[1], 2), round(w[2], 2), round(w[3], 2))
            if coord in seen:
                duplicates.append((w, seen[coord]))
            else:
                seen[coord] = w
        print(f"  Total words: {len(words)}")
        print(f"  Duplicate coordinates: {len(duplicates)}")
        if duplicates:
            print("  First 5 duplicates:")
            for d in duplicates[:5]:
                print(f"    Word 1: {d[0][4]} at {d[0][:4]}")
                print(f"    Word 2: {d[1][4]} at {d[1][:4]}")
    doc.close()

if __name__ == '__main__':
    main()
