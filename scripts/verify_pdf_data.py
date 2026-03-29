"""
Verify helpfulness claims against actual PDF source data.
Extracts key data points from the PDFs for the queries where
I made specific claims about what's "correct" or "wrong".
"""
import pdfplumber
import os
import re

PDF_DIR = r"C:\Users\MSI\Desktop\ARSII\rag\data_pdf"

def extract_text(pdf_name):
    path = os.path.join(PDF_DIR, pdf_name)
    if not os.path.exists(path):
        return f"[FILE NOT FOUND: {pdf_name}]"
    import warnings
    warnings.filterwarnings("ignore")
    try:
        with pdfplumber.open(path) as pdf:
            pages = []
            for p in pdf.pages:
                try:
                    t = p.extract_text()
                    if t:
                        pages.append(t)
                except Exception:
                    pass
        return "\n".join(pages)
    except Exception as e:
        return f"[ERROR reading {pdf_name}: {e}]"

out = open("pdf_verification.txt", "w", encoding="utf-8")

# ============================================================
# 1. AF110 — Storage conditions (U-1)
# Report claim: noobmaster correctly returns AF110 storage
# RAG_A.T.M returns TG MAX63 storage (wrong product, same text)
# Verify: What does AF110.pdf actually say about storage?
# ============================================================
out.write("=" * 80 + "\n")
out.write("1. AF110 STORAGE (Query U-1)\n")
out.write("=" * 80 + "\n")
text = extract_text("BVZyme TDS AF110.pdf")
# Find storage section
m = re.search(r'(Storage.*?)(?=\n[A-Z]{2,}|\Z)', text, re.I | re.S)
if m:
    out.write(f"AF110 Storage section:\n{m.group(1).strip()}\n\n")
else:
    out.write(f"No 'Storage' section found. Full text excerpt (last 500 chars):\n{text[-500:]}\n\n")

# Also check TG MAX63 for comparison
text2 = extract_text("BVZyme  TG MAX63 TDS.pdf")
m2 = re.search(r'(Storage.*?)(?=\n[A-Z]{2,}|\Z)', text2, re.I | re.S)
if m2:
    out.write(f"TG MAX63 Storage section:\n{m2.group(1).strip()}\n\n")
out.write(f"Are they identical? {m.group(1).strip() == m2.group(1).strip() if m and m2 else 'N/A'}\n\n")

# ============================================================
# 2. AF330 — Activity value (U-7)
# Report claim: noobmaster returns "Activity 11900 FAU/g"
# Verify: Does AF330.pdf actually say 11900 FAU/g?
# ============================================================
out.write("=" * 80 + "\n")
out.write("2. ALPHA-AMYLASE ACTIVITY VALUES (Query U-7)\n")
out.write("=" * 80 + "\n")
for pdf in ["BVZyme TDS AF330.pdf", "BVZyme TDS AF220.pdf", "BVZyme TDS AF110.pdf"]:
    text = extract_text(pdf)
    # Find activity section
    m = re.search(r'(Activity\s*[:\-]?\s*.*?)(?=\n[A-Z][a-z]|\nApplication|\nFunction|\nDosage|\Z)', text, re.I | re.S)
    if m:
        out.write(f"{pdf} Activity: {m.group(1).strip()}\n")
    else:
        # Search for FAU or SKB
        fau = re.findall(r'[\d,.]+ *(?:FAU|SKB|XylH|U)/g', text)
        if fau:
            out.write(f"{pdf} Activity values found: {fau}\n")
        else:
            out.write(f"{pdf} No activity section or values found\n")
            # Show text around 'Activity' if it exists
            idx = text.lower().find('activity')
            if idx >= 0:
                out.write(f"  Context around 'activity': ...{text[max(0,idx-30):idx+100]}...\n")
out.write("\n")

# ============================================================
# 3. ALLERGENS (U-3)
# Report claim: noobmaster returns "allergen: gluten"
# Verify: What allergens are actually listed in the PDFs?
# ============================================================
out.write("=" * 80 + "\n")
out.write("3. ALLERGEN INFORMATION (Query U-3)\n")
out.write("=" * 80 + "\n")
for pdf in sorted(os.listdir(PDF_DIR)):
    if not pdf.endswith('.pdf'):
        continue
    text = extract_text(pdf)
    m = re.search(r'(Allergen\w*\s*[:\-]?\s*.+?)(?=\nGMO|\nIoniz|\n[A-Z]{2,}|\Z)', text, re.I | re.S)
    if m:
        content = m.group(1).strip()
        if len(content) > 200:
            content = content[:200] + "..."
        out.write(f"{pdf}: {content}\n")
out.write("\n")

# ============================================================
# 4. SHELF LIFE (U-6)
# Report claim: noobmaster returns "24 months"
# Verify: What do PDFs actually say about shelf life/durability?
# ============================================================
out.write("=" * 80 + "\n")
out.write("4. SHELF LIFE / DURABILITY (Query U-6)\n")
out.write("=" * 80 + "\n")
shelf_life_data = set()
for pdf in sorted(os.listdir(PDF_DIR)):
    if not pdf.endswith('.pdf'):
        continue
    text = extract_text(pdf)
    m = re.search(r'((?:Date of|minimum durability|shelf.life|dur(?:ability|ee)).*?)(?=\n[A-Z]|\Z)', text, re.I | re.S)
    if m:
        content = m.group(1).strip()[:150]
        shelf_life_data.add(content)
        out.write(f"{pdf}: {content}\n")
out.write(f"\nUnique shelf life texts found: {len(shelf_life_data)}\n\n")

# ============================================================
# 5. PACKAGING (U-10)
# Report claim: noobmaster returns "Carton box of 25 kg"
# Verify: What packaging info exists in PDFs?
# ============================================================
out.write("=" * 80 + "\n")
out.write("5. PACKAGING INFORMATION (Query U-10)\n")
out.write("=" * 80 + "\n")
pkg_data = set()
for pdf in sorted(os.listdir(PDF_DIR)):
    if not pdf.endswith('.pdf'):
        continue
    text = extract_text(pdf)
    m = re.search(r'(Packag\w*\s*[:\-]?\s*.+?)(?=\nStorage|\nDate|\n[A-Z]{2,}|\Z)', text, re.I | re.S)
    if m:
        content = m.group(1).strip()[:150]
        pkg_data.add(content)
        out.write(f"{pdf}: {content}\n")
out.write(f"\nUnique packaging texts: {len(pkg_data)}\n\n")

# ============================================================
# 6. MICROBIAL SOURCE OF XYLANASE (U-8)
# Report claim: noobmaster returns "Bacillus subtilis"
# Verify: What do xylanase PDFs say about microbial source?
# ============================================================
out.write("=" * 80 + "\n")
out.write("6. MICROBIAL SOURCE - XYLANASE (Query U-8)\n")
out.write("=" * 80 + "\n")
xylanase_pdfs = [f for f in os.listdir(PDF_DIR) if 'HCB' in f or 'HCF' in f]
for pdf in sorted(xylanase_pdfs):
    text = extract_text(pdf)
    m = re.search(r'(Effective\s+material\s*[:\-]?\s*.+?)(?=\n[A-Z][a-z]|\nActivity|\nApplication|\Z)', text, re.I | re.S)
    if m:
        out.write(f"{pdf}: {m.group(1).strip()[:200]}\n")
    else:
        # look for Bacillus/Aspergillus/Trichoderma
        sources = re.findall(r'(?:Bacillus|Aspergillus|Trichoderma)\s+\w+', text, re.I)
        if sources:
            out.write(f"{pdf}: Sources found: {sources}\n")
        else:
            out.write(f"{pdf}: No microbial source found\n")
out.write("\n")

# ============================================================
# 7. LIPASE FUNCTION / TEXTURE (U-5)
# Report claim: noobmaster returns lipase texture improvement
# Verify: What do lipase PDFs say about function?
# ============================================================
out.write("=" * 80 + "\n")
out.write("7. LIPASE FUNCTION / TEXTURE (Query U-5)\n")
out.write("=" * 80 + "\n")
lipase_pdfs = [f for f in os.listdir(PDF_DIR) if 'L55' in f or 'L65' in f or 'L MAX' in f]
for pdf in sorted(lipase_pdfs):
    text = extract_text(pdf)
    m = re.search(r'(Function\s*[:\-]?\s*.+?)(?=\nDosage|\nOrgan|\n[A-Z]{2,}|\Z)', text, re.I | re.S)
    if m:
        out.write(f"{pdf}: {m.group(1).strip()[:200]}\n")
out.write("\n")

# ============================================================
# 8. XYLANASE EFFECT ON VOLUME (FR-4)
# Report claim: Both systems weak on explaining volume effect
# Verify: Do xylanase PDFs mention volume specifically?
# ============================================================
out.write("=" * 80 + "\n")
out.write("8. XYLANASE AND VOLUME (Query FR-4)\n")
out.write("=" * 80 + "\n")
for pdf in sorted(xylanase_pdfs):
    text = extract_text(pdf)
    # Check for volume mentions
    vol_matches = re.findall(r'.{0,60}volume.{0,60}', text, re.I)
    func_m = re.search(r'((?:Function|Application)\s*[:\-]?\s*.+?)(?=\nDosage|\nOrgan|\Z)', text, re.I | re.S)
    if func_m:
        out.write(f"{pdf} Function: {func_m.group(1).strip()[:200]}\n")
    if vol_matches:
        out.write(f"  Volume mentions: {vol_matches}\n")
    elif not func_m:
        out.write(f"{pdf}: No function section or volume mentions\n")
out.write("\n")

# ============================================================
# 9. OPTIMAL pH (U-4)
# Report claim: Both systems weak on pH info
# Verify: Do xylanase PDFs mention optimal pH?
# ============================================================
out.write("=" * 80 + "\n")
out.write("9. OPTIMAL pH FOR XYLANASE (Query U-4)\n")
out.write("=" * 80 + "\n")
for pdf in sorted(xylanase_pdfs):
    text = extract_text(pdf)
    ph_matches = re.findall(r'.{0,60}(?:pH|optimal).{0,60}', text, re.I)
    if ph_matches:
        for pm in ph_matches:
            out.write(f"{pdf}: {pm.strip()}\n")
    else:
        out.write(f"{pdf}: No pH information found\n")
out.write("\n")

# ============================================================
# 10. ACIDE ASCORBIQUE - PURPOSE (FR-3)
# Report claim: noobmaster answers about purpose
# Verify: What does the FR document say about purpose/role?
# ============================================================
out.write("=" * 80 + "\n")
out.write("10. ASCORBIC ACID PURPOSE (Query FR-3)\n")
out.write("=" * 80 + "\n")
text = extract_text("acide ascorbique.pdf")
# Find purpose/role/resume section
m = re.search(r'((?:Résumé|Resume|Propriétés|role|fonction|purpose).+?)(?=Dosage|Points?\s*Important|\Z)', text, re.I | re.S)
if m:
    out.write(f"Purpose section: {m.group(1).strip()[:500]}\n")
else:
    out.write(f"First 800 chars: {text[:800]}\n")
out.write("\n")

# ============================================================
# 11. DOSAGE RANGES VERIFICATION (COMP, FR-1, FR-2, EN-1, U-2)
# Verify actual dosage values match what both systems return
# ============================================================
out.write("=" * 80 + "\n")
out.write("11. DOSAGE RANGES - SOURCE VERIFICATION\n")
out.write("=" * 80 + "\n")

checks = [
    ("BVZyme TDS AF330.pdf", "alpha-amylase", "COMP/EN-1"),
    ("TDS BVZyme HCB708.pdf", "xylanase", "COMP/FR-2"),
    ("acide ascorbique.pdf", "ascorbic acid", "COMP"),
    ("TDS L65pdf.pdf", "lipase", "FR-1"),
    ("BVZyme  TG MAX64 TDS.pdf", "transglutaminase", "U-2"),
]

for pdf, enzyme, query in checks:
    text = extract_text(pdf)
    m = re.search(r'(Dosage\s*[:\-]?\s*.+?)(?=\nOrgan|\nPhysico|\nPackag|\nStorage|\nFOOD|\Z)', text, re.I | re.S)
    if m:
        content = m.group(1).strip()[:300]
        out.write(f"[{query}] {pdf} ({enzyme}): {content}\n\n")
    else:
        ppm = re.findall(r'[\d.]+\s*[-–]\s*[\d.]+\s*ppm', text)
        out.write(f"[{query}] {pdf} ({enzyme}): ppm values found: {ppm}\n\n")

out.close()
print("Written to pdf_verification.txt")
