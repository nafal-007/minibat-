"""
Main script to add /Span ActualText corrections to the OCR Stormwater PDF.

Strategy:
1. For each page (1-10), extract what fitz reads as text per MCID block
2. Compare with corrected text to find misspellings  
3. For each /P element with a misspelled word:
   - Add /ActualText to the element OR
   - Split into Span children with ActualText

Since the text is OCR encoded with custom font encoding, we cannot easily
split individual words within a single MCID block. 

BEST APPROACH: For each structure element (/P, /TD, etc.) on pages 1-10:
- Use fitz to read its text
- Compare with corrected text word by word
- If ANY word is wrong, add /ActualText to the ENTIRE element (the corrected version)
  This is allowed per PDF/UA spec (ActualText on any element)

This preserves all existing tags and only adds ActualText where words are wrong.
"""
import pikepdf
import fitz
import re
import difflib

pdf_input = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
corrected_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\compelx_corrected.txt"
pdf_output = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7_spelled.pdf"

# ── Step 1: Parse the corrected text by page ─────────────────────────────────
def parse_corrected_text(path):
    """Parse corrected text file into pages."""
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    pages = {}
    # Split by === PAGE N ===
    parts = re.split(r'===\s*PAGE\s+(\d+)\s*===', content)
    for i in range(1, len(parts), 2):
        page_num = int(parts[i])
        page_text = parts[i+1].strip()
        pages[page_num] = page_text
    return pages

corrected_pages = parse_corrected_text(corrected_path)
print(f"Loaded corrections for {len(corrected_pages)} pages")
for pn in sorted(corrected_pages.keys()):
    preview = corrected_pages[pn][:100].replace('\n', ' ')
    print(f"  Page {pn}: {preview}...")

# ── Step 2: Use fitz to get text per page ─────────────────────────────────────
def get_page_text_fitz(doc, page_idx):
    """Get all text from a page using fitz, preserving order."""
    page = doc[page_idx]
    return page.get_text("text")

# ── Step 3: Build word mapping ────────────────────────────────────────────────
def tokenize(text):
    """Split text into words, keeping only alphanumeric."""
    return re.findall(r'\b\w+\b', text.lower())

def find_misspelled_words(ocr_text, correct_text):
    """
    Compare OCR text with corrected text.
    Return set of (ocr_word, correct_word) pairs that differ.
    """
    ocr_words = tokenize(ocr_text)
    correct_words = tokenize(correct_text)
    
    mismatches = set()
    # Use SequenceMatcher to align words
    matcher = difflib.SequenceMatcher(None, ocr_words, correct_words)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'replace':
            for k in range(min(i2-i1, j2-j1)):
                ocr_w = ocr_words[i1+k]
                cor_w = correct_words[j1+k]
                if ocr_w != cor_w:
                    mismatches.add((ocr_w, cor_w))
    return mismatches

# ── Step 4: Extract MCID -> text mapping using fitz ───────────────────────────
def get_mcid_text_map_fitz(doc, page_idx):
    """Get MCID -> text mapping using fitz's structured text extraction."""
    page = doc[page_idx]
    # Get raw dict with blocks, lines, spans
    raw = page.get_text("rawdict", flags=fitz.TEXT_PRESERVE_WHITESPACE)
    
    mcid_text = {}
    for block in raw.get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                mcid = span.get("color", None)  # MCIDs are stored differently
    
    # Better: use page's structure with MCID
    # fitz can extract tags
    try:
        strt = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE | fitz.TEXT_MEDIABOX_CLIP)
        return strt
    except:
        return {}

# ── Step 5: Get decoded bytes and MCID blocks ─────────────────────────────────
def get_decoded_page_bytes(page_obj):
    contents = page_obj.get("/Contents")
    if contents is None:
        return b""
    if isinstance(contents, pikepdf.Array):
        data = b""
        for c in contents:
            data += c.read_bytes()
        return data
    return contents.read_bytes()

def extract_mcid_blocks(page_bytes_text):
    """
    Extract all MCID blocks from decoded content stream.
    Returns list of (mcid, raw_block_text) tuples.
    """
    blocks = []
    pattern = r'(?:/\w+\s+)?<<[^>]*?/MCID\s+(\d+)[^>]*?>>\s*BDC(.*?)EMC'
    for m in re.finditer(pattern, page_bytes_text, re.DOTALL):
        mcid = int(m.group(1))
        block = m.group(2)
        blocks.append((mcid, block))
    return blocks

# ── Main Processing ───────────────────────────────────────────────────────────
print("\nOpening PDF files...")
fitz_doc = fitz.open(pdf_input)

# Preview text for page 1
print(f"\n=== Page 1 fitz text (first 500 chars) ===")
p1_text = get_page_text_fitz(fitz_doc, 0)
print(p1_text[:500])

print(f"\n=== Page 1 corrected text (first 500 chars) ===")
print(corrected_pages.get(1, 'NOT FOUND')[:500])

# Compare
if 1 in corrected_pages:
    mismatches = find_misspelled_words(p1_text, corrected_pages[1])
    print(f"\nMismatches on page 1: {len(mismatches)}")
    for ocr_w, cor_w in sorted(mismatches)[:20]:
        print(f"  '{ocr_w}' -> '{cor_w}'")

fitz_doc.close()
