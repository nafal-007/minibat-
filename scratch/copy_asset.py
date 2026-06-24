import shutil
import os

def main():
    src = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.png"
    dst_dir = r"C:\Users\shahi\.gemini\antigravity-ide\brain\c284aae9-e1b2-4091-8fad-1e0492b2e33e"
    dst = os.path.join(dst_dir, "ASSERSION_21_7TH_PAGE_tagged.png")
    
    shutil.copy(src, dst)
    print(f"Copied visual asset to: {dst}")

if __name__ == '__main__':
    main()
