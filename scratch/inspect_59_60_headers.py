import fitz

def main():
    doc = fitz.open(r"new pdf\59-60.pdf")
    page = doc[0]
    words = page.get_text("words")
    
    # We want header words which have x_coordinate in (100.0, 120.0)
    header_words = [w for w in words if 100.0 <= w[0] <= 120.0]
    
    # Sort by y coordinate descending (portrait y, which is visual horizontal from left to right)
    header_words.sort(key=lambda w: w[1], reverse=True)
    
    # Print the words and their coordinates
    print("=== Page 0 Header Words (Sorted by portrait y / visual horizontal) ===")
    for w in header_words:
        print(f"  {w[4]:<20} | x_fitz: {w[0]:.2f} | y_fitz: {w[1]:.2f} | bbox: ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f})")
        
    doc.close()

if __name__ == '__main__':
    main()
