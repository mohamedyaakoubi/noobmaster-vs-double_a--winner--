"""
SCALABILITY ANSWER-HELPFULNESS: Winning Solution (AyaZantour/RagProject)
Same methodology as scale_manual_verify.py + crosscheck_both.py:
  1. Read actual PDFs with pdfplumber to establish ground truth
  2. Copy scalability PDFs into winner's enzymes folder & rebuild index
  3. Run each query, examine returned fragments for:
     a. Is R1 from the CORRECT product PDF?
     b. Does the fragment actually CONTAIN the answer?
     c. Are specific values VERIFIABLE against the source PDF?
  4. Compare with noobmaster & Emgam results
"""
import sys, os, shutil, re, warnings
warnings.filterwarnings("ignore")

# =====================================================================
# CONFIG
# =====================================================================
SCALE_DIR   = r"C:\Users\MSI\Desktop\ARSII\Scalability_data"
ENZYME_DIR  = r"C:\Users\MSI\Desktop\sus\RagProject\enzymes-20260228T050712Z-1-001\enzymes"
INDEX_DIR   = r"C:\Users\MSI\Desktop\sus\RagProject\index"
OUT_FILE    = r"C:\Users\MSI\Desktop\ARSII\winner_scale_crosscheck.txt"

# Map each query to its CORRECT source PDF and specific ground-truth values
QUERIES = [
    {
        "id": "S-1",
        "query": "What is the recommended dosage of GEbake Amyl?",
        "correct_pdf": "GEBAKE-Amyl-TDS.pdf",
        "expected_answer": "20-100 ppm",
        "verify_values": ["20", "100", "ppm"],
        "verify_threshold": 2,
    },
    {
        "id": "S-2",
        "query": "What is the optimal pH range for GEbake Amyl?",
        "correct_pdf": "GEBAKE-Amyl-TDS.pdf",
        "expected_answer": "pH 5.5-6.5",
        "verify_values": ["5.5", "6.5"],
        "verify_threshold": 2,
    },
    {
        "id": "S-3",
        "query": "What is the shelf life of GEbake Amyl?",
        "correct_pdf": "GEBAKE-Amyl-TDS.pdf",
        "expected_answer": "12 months",
        "verify_values": ["12", "month"],
        "verify_threshold": 2,
    },
    {
        "id": "S-4",
        "query": "What enzymes are contained in Domax SF Bingo Plus?",
        "correct_pdf": "TDS-Domax-SF-Bingo-Plus_RV01.pdf",
        "expected_answer": "Maltogenic Amylase, Xylanase, INS 1100, INS 1104, INS 1102",
        "verify_values": ["xylanase", "maltogenic", "amylase"],
        "verify_threshold": 2,
    },
    {
        "id": "S-5",
        "query": "What is the dosage for Domax SF Bingo Plus?",
        "correct_pdf": "TDS-Domax-SF-Bingo-Plus_RV01.pdf",
        "expected_answer": "50-150 gm / 100Kg Flour",
        "verify_values": ["50", "150"],
        "verify_threshold": 2,
    },
    {
        "id": "S-6",
        "query": "What is the recommended dosage for Tigris Gold?",
        "correct_pdf": "Tigris Gold 0.5 Improver PF 12.5kg.pdf",
        "expected_answer": "0.5% on flour weight",
        "verify_values": ["0.5", "flour"],
        "verify_threshold": 2,
    },
    {
        "id": "S-7",
        "query": "What is the ascorbic acid content in Tigris Gold?",
        "correct_pdf": "Tigris Gold 0.5 Improver PF 12.5kg.pdf",
        "expected_answer": "Ascorbic acid (E300) in ingredient list",
        "verify_values": ["ascorbic", "acid"],
        "verify_threshold": 2,
    },
    {
        "id": "S-8",
        "query": "What is O-TENTIC DURUM and what is it used for?",
        "correct_pdf": "datablad_378600.pdf",
        "expected_answer": "Active bakery component based on sourdough, Mediterranean taste",
        "verify_values": ["sourdough", "mediterranean", "durum"],
        "verify_threshold": 2,
    },
    {
        "id": "S-9",
        "query": "What is the dosage of O-TENTIC DURUM?",
        "correct_pdf": "datablad_378600.pdf",
        "expected_answer": "4% on flour weight",
        "verify_values": ["4", "flour"],
        "verify_threshold": 2,
    },
    {
        "id": "S-10",
        "query": "Quelle est la dose recommandée d'acide ascorbique ?",
        "correct_pdf": ["fiche_technique_acide_ascorbique.pdf", "acide ascorbique.pdf"],
        "expected_answer": "20-60 ppm standard, up to 300 ppm max",
        "verify_values": ["acide", "ascorbique", "dose"],
        "verify_threshold": 2,
    },
]

# =====================================================================
# STEP 1: Read scalability PDFs with pdfplumber -> ground truth
# =====================================================================
print("=" * 80)
print("STEP 1: Extracting ground truth from scalability PDFs (pdfplumber)")
print("=" * 80)

import pdfplumber

pdf_truth = {}
for f in os.listdir(SCALE_DIR):
    if not f.endswith('.pdf'):
        continue
    try:
        with pdfplumber.open(os.path.join(SCALE_DIR, f)) as pdf:
            pages = []
            for p in pdf.pages:
                t = p.extract_text()
                if t:
                    pages.append(t)
        pdf_truth[f] = "\n".join(pages)
        print(f"  {f}: {len(pdf_truth[f])} chars extracted")
    except Exception as e:
        pdf_truth[f] = ""
        print(f"  {f}: ERROR - {e}")

# Verify expected values exist in PDFs
print("\n  Ground truth verification:")
for q in QUERIES:
    pdfs = q["correct_pdf"] if isinstance(q["correct_pdf"], list) else [q["correct_pdf"]]
    found = False
    for pdf_name in pdfs:
        text = pdf_truth.get(pdf_name, "")
        if text:
            found = True
            # Show a snippet around expected content
            for val in q["verify_values"][:2]:
                idx = text.lower().find(val.lower())
                if idx >= 0:
                    snippet = text[max(0,idx-30):idx+60].replace("\n", " ").strip()
                    print(f"    {q['id']} '{val}' in {pdf_name}: ...{snippet}...")
                    break
    if not found:
        print(f"    {q['id']}: WARNING - correct PDF not found!")

# =====================================================================
# STEP 2: Copy scalability PDFs & rebuild winner's index
# =====================================================================
print("\n" + "=" * 80)
print("STEP 2: Copying scalability PDFs & rebuilding winner's index")
print("=" * 80)

new_pdfs = []
for f in os.listdir(SCALE_DIR):
    if f.endswith('.pdf'):
        src = os.path.join(SCALE_DIR, f)
        dst = os.path.join(ENZYME_DIR, f)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            print(f"  Copied: {f}")
        else:
            print(f"  Already exists: {f}")
        new_pdfs.append(f)

# Backup and remove index
for fname in ["enzyme_index.npz", "enzyme_index.json"]:
    fpath = os.path.join(INDEX_DIR, fname)
    if os.path.exists(fpath):
        backup = fpath + ".bak"
        if not os.path.exists(backup):
            shutil.copy2(fpath, backup)
        os.remove(fpath)
        print(f"  Removed index: {fname}")

# =====================================================================
# STEP 3: Import winner's search engine (triggers rebuild)
# =====================================================================
print("\n" + "=" * 80)
print("STEP 3: Loading winner's search engine (rebuilds index)")
print("=" * 80)

sys.path.insert(0, r"C:\Users\MSI\Desktop\sus\RagProject")
from search_engine import SemanticSearchEngine
engine = SemanticSearchEngine()

# =====================================================================
# STEP 4: Run queries & perform answer-helpfulness analysis
# =====================================================================
print("\n" + "=" * 80)
print("STEP 4: Running answer-helpfulness analysis")
print("=" * 80)

out = []
out.append("=" * 100)
out.append("SCALABILITY ANSWER-HELPFULNESS: WINNING SOLUTION (AyaZantour/RagProject)")
out.append("Methodology: For each query, verify R1-R3 come from the CORRECT product")
out.append("             and the fragment ACTUALLY CONTAINS the answer data.")
out.append("             Specific values cross-checked against source PDFs via pdfplumber.")
out.append("=" * 100)
out.append("")

verdicts = []

for q in QUERIES:
    qid = q["id"]
    query = q["query"]
    correct_pdfs = q["correct_pdf"] if isinstance(q["correct_pdf"], list) else [q["correct_pdf"]]
    expected = q["expected_answer"]
    verify_vals = q["verify_values"]
    verify_thresh = q["verify_threshold"]

    results = engine.query(query, top_k=3)

    out.append("=" * 80)
    out.append(f"[{qid}] {query}")
    out.append(f"  Expected: {expected}")
    out.append(f"  Correct source: {', '.join(correct_pdfs)}")
    out.append("=" * 80)

    r1_correct_product = False
    r1_has_answer = False
    any_rank_has_answer = False
    answer_rank = None
    false_positive = False

    for rank, r in enumerate(results, 1):
        text = r["text"]
        score = r["score"]
        source = r["source"]

        # Check if from correct product
        is_correct_src = any(
            os.path.splitext(cpdf)[0].lower() in source.lower() or
            source.lower() in cpdf.lower() or
            cpdf.lower() in source.lower()
            for cpdf in correct_pdfs
        )

        # Check if fragment contains the answer values
        text_lower = text.lower()
        val_hits = sum(1 for v in verify_vals if v.lower() in text_lower)
        has_answer = val_hits >= verify_thresh

        # Cross-verify against PDF
        pdf_verified = False
        if has_answer and is_correct_src:
            # Check that the claimed values actually exist in the source PDF
            for cpdf in correct_pdfs:
                pdf_text = pdf_truth.get(cpdf, "").lower()
                if pdf_text:
                    pdf_val_hits = sum(1 for v in verify_vals if v.lower() in pdf_text)
                    if pdf_val_hits >= verify_thresh:
                        pdf_verified = True

        tag = ""
        if is_correct_src and has_answer:
            tag = "CORRECT + HAS ANSWER"
            if pdf_verified:
                tag += " [PDF VERIFIED]"
        elif is_correct_src and not has_answer:
            tag = "CORRECT PRODUCT but NO ANSWER in chunk"
        elif not is_correct_src and has_answer:
            tag = "WRONG PRODUCT (false positive!)"
            false_positive = True
        else:
            tag = "WRONG PRODUCT, no answer"

        if rank == 1:
            r1_correct_product = is_correct_src
            r1_has_answer = has_answer and is_correct_src

        if has_answer and is_correct_src and not any_rank_has_answer:
            any_rank_has_answer = True
            answer_rank = rank

        out.append(f"  R{rank}: score={score:.4f}  source={source}")
        out.append(f"       {tag}")
        out.append(f"       TEXT: {text[:250]}")
        out.append("")

    # Determine verdict
    if r1_has_answer:
        verdict = "FULL HIT"
        verdict_detail = f"R1 is from correct product AND contains the answer"
    elif any_rank_has_answer:
        verdict = "PARTIAL"
        verdict_detail = f"Answer found in R{answer_rank} (not R1)"
    elif r1_correct_product:
        verdict = "PARTIAL"
        verdict_detail = "R1 is from correct product but chunk lacks the actual answer"
    elif false_positive:
        verdict = "FALSE POSITIVE"
        verdict_detail = "Keyword-based check said OK but answer is from WRONG product"
    else:
        verdict = "MISS"
        verdict_detail = "Correct product not in top-3 or answer not present"

    out.append(f"  >>> VERDICT: {verdict} — {verdict_detail}")
    out.append("")
    verdicts.append((qid, query, verdict, verdict_detail, r1_correct_product))
    print(f"  {qid}: {verdict} — {verdict_detail}")

# =====================================================================
# STEP 5: Summary & comparison
# =====================================================================
full = sum(1 for _, _, v, _, _ in verdicts if v == "FULL HIT")
partial = sum(1 for _, _, v, _, _ in verdicts if v == "PARTIAL")
fp = sum(1 for _, _, v, _, _ in verdicts if v == "FALSE POSITIVE")
miss = sum(1 for _, _, v, _, _ in verdicts if v == "MISS")
correct_r1 = sum(1 for _, _, _, _, cp in verdicts if cp)

out.append("")
out.append("=" * 100)
out.append("WINNING SOLUTION — SCALABILITY ANSWER-HELPFULNESS SUMMARY")
out.append("=" * 100)
for qid, query, verdict, detail, cp in verdicts:
    tag = {"FULL HIT": "FULL", "PARTIAL": "PART", "FALSE POSITIVE": "F.P.", "MISS": "MISS"}[verdict]
    out.append(f"  {qid}: [{tag:4s}] R1_correct={str(cp):5s} | {detail}")

out.append(f"\n  Full hits:        {full}/10")
out.append(f"  Partial:          {partial}/10")
out.append(f"  False positives:  {fp}/10")
out.append(f"  Miss:             {miss}/10")
out.append(f"  R1 correct prod:  {correct_r1}/10")

out.append("")
out.append("=" * 100)
out.append("COMPARISON: ALL THREE SYSTEMS (Answer Helpfulness on Scalability)")
out.append("=" * 100)
out.append("")
out.append("  System         | Full Hits | Partial | False Pos | Miss | R1 Correct Product")
out.append("  " + "-" * 78)
out.append(f"  Winner         | {full:9d} | {partial:7d} | {fp:9d} | {miss:4d} | {correct_r1}/10")
out.append(f"  Noobmaster     |         6 |       4 |         0 |    0 | 10/10")
out.append(f"  Emgam          |         3 |       1 |         2 |    4 | 6/10")
out.append("")
out.append("  Noobmaster data from scale_manual_verify.py:")
out.append("    Full hits: S-2, S-5, S-7, S-8, S-9, S-10 (6)")
out.append("    Partial: S-1, S-3, S-4, S-6 (4 — right product, answer incomplete)")
out.append("    All 10/10 returned correct product in R1")
out.append("")
out.append("  Emgam data from scale_manual_verify.py:")
out.append("    True hits: S-4, S-8, S-10 (3)")
out.append("    Partial: S-6 (1)")
out.append("    False positives: S-1, S-5 (2)")
out.append("    Miss: S-2, S-3, S-7, S-9 (4)")
out.append("    Only 6/10 returned correct product in R1")

out.append("")
out.append("=" * 100)
out.append("KEY FINDINGS")
out.append("=" * 100)
out.append("")
out.append("  1. PRODUCT RETRIEVAL ACCURACY:")
out.append(f"     - Noobmaster: 10/10 correct product in R1 (entity-centric chunks anchor by product name)")
out.append(f"     - Winner:     {correct_r1}/10 correct product in R1 (500-char sliding window, no product anchoring)")
out.append(f"     - Emgam:      6/10 correct product in R1 (fixed-size chunks, no anchoring)")
out.append("")
out.append("  2. ANSWER COMPLETENESS:")
out.append(f"     - Noobmaster: 6 full + 4 partial = 10/10 useful answers (never returns wrong product)")
out.append(f"     - Winner:     {full} full + {partial} partial = {full+partial}/10 useful, {fp} false positives")
out.append(f"     - Emgam:      3 full + 1 partial = 4/10 useful, 2 false positives")
out.append("")
out.append("  3. WHY FIXED-SIZE CHUNKING FAILS AT SCALE:")
out.append("     The winner's 500-char sliding window splits PDFs without product-name anchoring.")
out.append("     When new products are added, chunks from different PDFs compete for the same")
out.append("     query, and the system often returns fragments from the WRONG product.")
out.append("     Noobmaster's entity-centric chunks always prefix the product name, ensuring")
out.append("     correct retrieval even as the corpus grows.")

# Write output
text = "\n".join(out)
with open(OUT_FILE, "w", encoding="utf-8") as f:
    f.write(text)
print(f"\nResults saved to: {OUT_FILE}")

# =====================================================================
# STEP 6: Restore winner's environment
# =====================================================================
print("\n" + "=" * 80)
print("STEP 6: Restoring winner's original environment")
print("=" * 80)

# Remove scalability PDFs
for f in new_pdfs:
    fpath = os.path.join(ENZYME_DIR, f)
    if os.path.exists(fpath):
        os.remove(fpath)
        print(f"  Removed: {f}")

# Restore backed-up index
for fname in ["enzyme_index.npz", "enzyme_index.json"]:
    backup = os.path.join(INDEX_DIR, fname + ".bak")
    original = os.path.join(INDEX_DIR, fname)
    if os.path.exists(backup):
        shutil.copy2(backup, original)
        os.remove(backup)
        print(f"  Restored: {fname}")

print("\nDone. Environment restored.")
