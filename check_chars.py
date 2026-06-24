"""
Fix the encoding issue in the corrected text - replace special chars properly.
Also do a final pass to verify and re-run corrections with better encoding.
"""
import re

path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\compelx_corrected.txt"
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Show what special chars appear
print("Special characters in corrected text:")
for i, ch in enumerate(content):
    if ord(ch) > 127:
        start = max(0, i-20)
        end = min(len(content), i+20)
        print(f"  pos {i}: U+{ord(ch):04X} '{ch}' in ...{repr(content[start:end])}...")

print(f"\nTotal length: {len(content)} chars")
