import fitz
import json

def find_missing_words():
    # Load perfect structure json
    with open("sample_structure_perfect.json", encoding="utf-8") as f:
        struct_data = json.load(f)
        
    json_words_p0 = []
    json_words_p1 = []
    
    def collect_json_words(node):
        if isinstance(node, dict):
            if "Words" in node:
                pg = node["Page"]
                words = node["Words"]
                if pg == 0:
                    json_words_p0.extend(words)
                elif pg == 1:
                    json_words_p1.extend(words)
            for kid in node.get("Kids", []):
                collect_json_words(kid)
                
    collect_json_words(struct_data)
    
    # Load input PDF
    doc = fitz.open("new pdf/proj 21.pdf")
    
    print(f"JSON Page 0 word count: {len(json_words_p0)}")
    print(f"JSON Page 1 word count: {len(json_words_p1)}")
    
    # Let's count PDF words
    pdf_words_p0 = doc[0].get_text("words")
    pdf_words_p1 = doc[1].get_text("words")
    print(f"PDF Page 0 word count: {len(pdf_words_p0)}")
    print(f"PDF Page 1 word count: {len(pdf_words_p1)}")
    
    doc.close()

if __name__ == "__main__":
    find_missing_words()
