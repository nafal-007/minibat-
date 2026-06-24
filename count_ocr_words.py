import json

def count():
    for enc in ["utf-16", "utf-8", "utf-8-sig"]:
        try:
            with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\ocr_page_5.json", "r", encoding=enc) as f:
                data = json.load(f)
            words = []
            for line in data["Lines"]:
                for word in line["Words"]:
                    words.append(word["Text"])
            print(f"OCR Page 5 words ({enc}):", len(words))
            return
        except Exception as e:
            print(f"Failed with {enc}: {e}")

count()
