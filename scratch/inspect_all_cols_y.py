import fitz

def main():
    doc = fitz.open(r"new pdf\59-60.pdf")
    page = doc[0]
    words = page.get_text("words")
    
    # Let's inspect a data line that is a main row
    # E.g. x = 192.15 (FHLBanks main row)
    main_row_words = [w for w in words if abs(w[0] - 192.15) < 1.0]
    main_row_words.sort(key=lambda w: w[1], reverse=True)
    
    print("=== Main Row (x=192.15) Word Visual Coordinates ===")
    for w in main_row_words:
        print(f"  Word: {w[4]:<25} | y_fitz: {w[1]:.2f}")
        
    # Let's also inspect a sub-row: x = 198.15
    sub_row_words = [w for w in words if abs(w[0] - 198.15) < 1.0]
    sub_row_words.sort(key=lambda w: w[1], reverse=True)
    print("\n=== Sub Row (x=198.15) Word Visual Coordinates ===")
    for w in sub_row_words:
        print(f"  Word: {w[4]:<25} | y_fitz: {w[1]:.2f}")
        
    doc.close()

if __name__ == '__main__':
    main()
