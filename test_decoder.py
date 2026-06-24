import re
import sys

def decode_string(s):
    ords = [ord(c) for c in s]
    clean_ords = [o for o in ords if o != 0]
    return "".join(chr(o + 29) for o in clean_ords)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_dump.txt", 'r', encoding='utf-8') as f:
        content = f.read()
    
    # We want to find pattern like Text: '...' and decode the string inside
    # In python, eval of the repr might be needed, or we can use regex to find '\x00...'
    def repl(match):
        hex_str = match.group(1)
        # Convert raw string representing bytes back to unicode characters
        # By evaluating the literal string
        try:
            val = eval(f"'{hex_str}'")
            decoded = decode_string(val)
            return f"Text: {decoded!r}"
        except Exception as e:
            return match.group(0)
            
    decoded_content = re.sub(r"Text:\s*'([^']+)'", repl, content)
    
    with open(r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_decoded.txt", 'w', encoding='utf-8') as f:
        f.write(decoded_content)
        
    print("Decoded file written to sample_structure_decoded.txt")

if __name__ == '__main__':
    main()
