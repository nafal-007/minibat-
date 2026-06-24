import os

def main():
    root = r"c:\Users\shahi\OneDrive\Desktop\antigravity"
    for dirpath, dirnames, filenames in os.walk(root):
        for f in filenames:
            if f.lower().endswith(".pdf"):
                print(os.path.join(dirpath, f))

if __name__ == '__main__':
    main()
