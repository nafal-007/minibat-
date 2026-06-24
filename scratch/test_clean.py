import re

PHRASE_CORRECTIONS = {
    "Wort Unit˸ j": "Work Unit:",
    "Wort Unit˸": "Work Unit:",
    "Pfeaaa apacify tha name and poattton tor": "Please specify the name and position for",
    "Comments˸": "Comments:",
    "Nome": "Name",
    "Rate VT2 Hour*": "Rate VT2 Hours",
    "VT2 Hours Benefit Rale": "VT2 Hours Benefit Rate",
    
    "Darnel MÇchn": "Daniel Machin",
    "T mot by Stocxanj": "Timothy Stockard",
    "Ar m'n KobiUS": "Armin Kobilus",
    "Marily n Morrison [ Code Officer": "Marilyn Morrison | Code Officer",
    "Marily n Morrison": "Marilyn Morrison",
    "Mat! Orth": "Matt Orth",
    "Patrik MÆfcado ! \x93Ç": "Patrick Mercado",
    "Patrik MÆfcado": "Patrick Mercado",
    "W*am Payre 1 TkaHl": "William Payne | Team 1",
    "W*am Payre": "William Payne",
    "Robb Liguori | Coda Dffiew": "Robb Liguori | Code Official",
    "Robb Liguori": "Robb Liguori",
    "Natali* McDonald | Team ˺": "Natasha McDonald | Team 3",
    "Natali* McDonald": "Natasha McDonald",
    
    "| Team 10": "Team 10",
    "| Building Inspector": "Building Inspector",
    "| Plans Examiner": "Plans Examiner",
    "| Team 1": "Team 1",
    "| FiÆki Suetter": "Field Surveyor",
    "| mmi": "Team 1",
    "Ç.n pi pro pes |": "Plans Examiner",
}

def clean_text(text):
    original = text
    # 1. Phrase corrections
    for k, v in PHRASE_CORRECTIONS.items():
        if text.strip() == k:
            text = v
            break
        if k in text:
            text = text.replace(k, v)
            
    # 2. Character-level replacements
    trans = {
        '˶': '8',
        'ˣ': '7',
        '˵': '5',
        'ˤ': '6',
        '˺': '3',
        '˸': ':',
        '˹': '9',
        '⁃': '-',
        '\u2061': '',
    }
    for c, r in trans.items():
        text = text.replace(c, r)
        
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def main():
    with open('scratch/all_cell_texts.txt', 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    with open('scratch/test_clean_output.txt', 'w', encoding='utf-8') as out:
        out.write("--- Testing clean_text ---\n")
        count = 0
        for line in lines:
            line = line.strip()
            if not line: continue
            # Format is: Page P, MCID M: 'Text'
            m = re.match(r"Page (\d+), MCID (\d+): '(.*)'", line)
            if m:
                pg, mcid, orig_text = m.groups()
                cleaned = clean_text(orig_text)
                if cleaned != orig_text:
                    out.write(f"Page {pg}, MCID {mcid}: {orig_text!r} -> {cleaned!r}\n")
                    count += 1
        out.write(f"\nChanged {count} cell texts.\n")
    print(f"Results written. Changed {count} cell texts.")

if __name__ == '__main__':
    main()
