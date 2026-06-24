import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_proj = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    p_sample = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    
    d_proj = fitz.open(p_proj)
    d_sample = fitz.open(p_sample)
    
    for page_idx in range(2):
        print(f"\n=== PAGE {page_idx} ===")
        w_proj = d_proj[page_idx].get_text("words")
        w_sample = d_sample[page_idx].get_text("words")
        
        print(f"proj 21.pdf has {len(w_proj)} words, sample has {len(w_sample)} words")
        
        # Print first 10 words of each for comparison
        print("  proj 21.pdf first 10:")
        for i in range(min(10, len(w_proj))):
            w = w_proj[i]
            print(f"    {i}: bbox=({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | Text={w[4]!r}")
            
        print("  sample tagged pdf.pdf first 10:")
        for i in range(min(10, len(w_sample))):
            w = w_sample[i]
            print(f"    {i}: bbox=({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f}) | Text={w[4]!r}")
            
    d_proj.close()
    d_sample.close()

if __name__ == '__main__':
    main()
