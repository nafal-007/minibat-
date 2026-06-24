import re
import sys

def check_collisions():
    sys.stdout.reconfigure(encoding='utf-8')
    with open("scratch/reg_struct_out.txt", encoding="utf-8") as f:

        content = f.read()
        
    # We look for lines starting with "  Col X: '...'"
    # and check if the value inside quotes contains multiple space-separated number-like tokens.
    lines = content.splitlines()
    for line in lines:
        if line.startswith("  Col "):
            # Extract column index and content
            m = re.match(r"  Col (\d+): '(.*)'", line)
            if m:
                col_idx = int(m.group(1))
                text = m.group(2).strip()
                # Split by spaces and filter out noise like |, ====, !, o, *, empty
                tokens = [t for t in text.split() if t not in ("|", "====", "======", "!", "o", "*", "I", "l", "")]
                if len(tokens) > 1:
                    print(f"Collision/Multi-token in line: {line}")

if __name__ == "__main__":
    check_collisions()
