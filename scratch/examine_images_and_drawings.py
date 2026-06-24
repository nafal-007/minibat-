import fitz

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
doc = fitz.open(pdf_path)

output_file = r"c:\Users\shahi\OneDrive\Desktop\antigravity\scratch\images_drawings_info.txt"

with open(output_file, "w", encoding="utf-8") as f:
    for page_idx in range(len(doc)):
        page = doc[page_idx]
        f.write(f"\n================ PAGE {page_idx} ================\n")
        
        # Get image list
        img_info_list = page.get_image_info()
        f.write(f"Images count in info: {len(img_info_list)}\n")
        for idx, img in enumerate(img_info_list):
            f.write(f"  Image {idx}: {img}\n")
            
        # Get drawings list
        drawings = page.get_drawings()
        f.write(f"Drawings count: {len(drawings)}\n")
        for idx, d in enumerate(drawings[:10]):
            f.write(f"  Drawing {idx}: type {d['type']}, rect {d['rect']}, items {len(d['items'])}\n")
            
print(f"Successfully wrote images and drawings info to {output_file}")
