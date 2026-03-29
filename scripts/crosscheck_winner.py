"""
CROSS-CHECK: Winning solution (AyaZantour/RagProject) fragments verified against
PDF source data. Same methodology as crosscheck_both.py / crosscheck_emgam.py.

Runs the 16 queries, then for each fragment:
  1. Identifies the source PDF
  2. Verifies claimed values exist in the PDF
  3. Assesses answer relevance (correct product? correct data type?)
"""
import sys, os, re, warnings
warnings.filterwarnings("ignore")
import pdfplumber

PDF_DIR = r"C:\Users\MSI\Desktop\ARSII\rag\data_pdf"

# Cache all PDF text
pdf_cache = {}
for f in os.listdir(PDF_DIR):
    if f.endswith('.pdf'):
        try:
            with pdfplumber.open(os.path.join(PDF_DIR, f)) as pdf:
                pages = []
                for p in pdf.pages:
                    try:
                        t = p.extract_text()
                        if t:
                            pages.append(t)
                    except Exception:
                        pass
            pdf_cache[f] = "\n".join(pages)
        except Exception as e:
            pdf_cache[f] = f"[ERROR: {e}]"


def verify_value(pdf_name, value_str):
    """Check if a specific value string appears in a PDF."""
    text = pdf_cache.get(pdf_name, "")
    if not text:
        return f"PDF NOT FOUND: {pdf_name}"
    if value_str in text:
        return "VERIFIED"
    for dash in ["\u2013", "\u2014"]:
        if value_str.replace("-", dash) in text:
            return "VERIFIED (dash variant)"
    if re.search(value_str.replace("-", r"\s*[-\u2013\u2014]\s*"), text):
        return "VERIFIED (spacing variant)"
    return "NOT FOUND IN PDF"


def find_section(pdf_name, pattern, context=200):
    text = pdf_cache.get(pdf_name, "")
    m = re.search(pattern, text, re.I | re.S)
    if m:
        start = m.start()
        return text[start:start+context].strip()
    return None


# =====================================================================
# Load winner's search engine
# =====================================================================
sys.path.insert(0, r"C:\Users\MSI\Desktop\sus\RagProject")
from search_engine import SemanticSearchEngine
engine = SemanticSearchEngine()

QUERIES = [
    ("COMP", "Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, de xylanase et d'acide ascorbique ?"),
    ("FR-1", "Quel dosage de lipase pour la panification ?"),
    ("FR-2", "Quel dosage de xylanase en boulangerie ?"),
    ("FR-3", "À quoi sert l'acide ascorbique en boulangerie ?"),
    ("FR-4", "Quel est l'effet de la xylanase sur le volume du pain ?"),
    ("EN-1", "What is the recommended dosage of alpha-amylase for bread?"),
    ("U-1",  "What are the storage conditions for BVZyme AF110?"),
    ("U-2",  "Quelle est la dose recommandée de transglutaminase ?"),
    ("U-3",  "Does BVZyme contain allergens?"),
    ("U-4",  "What is the optimal pH for xylanase activity?"),
    ("U-5",  "How does lipase improve bread texture?"),
    ("U-6",  "What is the shelf life of BVZyme enzymes?"),
    ("U-7",  "Quelle est l'activité enzymatique de l'alpha-amylase ?"),
    ("U-8",  "What is the microbial source of BVZyme xylanase?"),
    ("U-9",  "How to combine alpha-amylase and xylanase for bread?"),
    ("U-10", "What packaging is used for BVZyme products?"),
]

# Expected answer data for each query: what product(s) and what data type should appear
EXPECTED = {
    "COMP": {
        "relevant_products": ["AF", "amylase", "HCF", "xylanase", "ascorbique", "ascorbic"],
        "data_type": "dosage values for alpha-amylase + xylanase + ascorbic acid",
        "key_values": [("2-10", "alpha-amylase dosage"), ("15-35", "xylanase dosage"), ("50-75", "ascorbic acid dosage")],
    },
    "FR-1": {
        "relevant_products": ["L55", "L65", "L MAX", "lipase"],
        "data_type": "lipase dosage",
        "key_values": [("5-50", "lipase dosage"), ("5-60", "lipase dosage"), ("2-20", "lipase dosage")],
    },
    "FR-2": {
        "relevant_products": ["HCF", "HCB", "xylanase"],
        "data_type": "xylanase dosage",
        "key_values": [("15-35", "xylanase dosage"), ("5-20", "xylanase dosage"), ("5-30", "xylanase dosage")],
    },
    "FR-3": {
        "relevant_products": ["ascorbique", "ascorbic", "E300"],
        "data_type": "ascorbic acid purpose/function",
        "key_values": [("oxydant", "function"), ("gluten", "function"), ("volume", "effect")],
    },
    "FR-4": {
        "relevant_products": ["HCF", "HCB", "xylanase"],
        "data_type": "xylanase effect on bread volume",
        "key_values": [("volume", "effect"), ("extensib", "gluten effect"), ("oven spring", "effect")],
    },
    "EN-1": {
        "relevant_products": ["AF", "amylase"],
        "data_type": "alpha-amylase dosage",
        "key_values": [("2-10", "amylase dosage"), ("5-25", "amylase dosage")],
    },
    "U-1": {
        "relevant_products": ["AF110"],
        "data_type": "storage conditions for AF110",
        "key_values": [("cool", "storage"), ("dry", "storage"), ("20", "temperature")],
    },
    "U-2": {
        "relevant_products": ["TG", "transglutaminase"],
        "data_type": "transglutaminase dosage",
        "key_values": [("ppm", "dosage unit")],
    },
    "U-3": {
        "relevant_products": ["allergen", "wheat", "gluten", "soy"],
        "data_type": "allergen information",
        "key_values": [("allergen", "allergen info"), ("wheat", "allergen"), ("gluten", "allergen")],
    },
    "U-4": {
        "relevant_products": ["HCF", "HCB", "xylanase"],
        "data_type": "xylanase optimal pH",
        "key_values": [("pH", "pH value")],
    },
    "U-5": {
        "relevant_products": ["L55", "L65", "L MAX", "lipase"],
        "data_type": "lipase effect on bread texture",
        "key_values": [("texture", "effect"), ("crumb", "effect"), ("soft", "effect")],
    },
    "U-6": {
        "relevant_products": ["BVZyme", "shelf"],
        "data_type": "shelf life",
        "key_values": [("24", "months"), ("12", "months"), ("shelf", "shelf life")],
    },
    "U-7": {
        "relevant_products": ["AF", "amylase"],
        "data_type": "alpha-amylase enzymatic activity",
        "key_values": [("FAU", "activity unit"), ("SKB", "activity unit")],
    },
    "U-8": {
        "relevant_products": ["HCF", "HCB", "xylanase"],
        "data_type": "microbial source of xylanase",
        "key_values": [("aspergillus", "source"), ("trichoderma", "source")],
    },
    "U-9": {
        "relevant_products": ["AF", "amylase", "HCF", "HCB", "xylanase"],
        "data_type": "combining alpha-amylase and xylanase",
        "key_values": [("amylase", "enzyme"), ("xylanase", "enzyme")],
    },
    "U-10": {
        "relevant_products": ["BVZyme", "packaging", "carton", "kg"],
        "data_type": "packaging information",
        "key_values": [("25 kg", "packaging"), ("carton", "packaging"), ("kg", "packaging")],
    },
}

OUT_FILE = r"C:\Users\MSI\Desktop\ARSII\winner_crosscheck.txt"
out = open(OUT_FILE, "w", encoding="utf-8")

out.write("=" * 100 + "\n")
out.write("WINNING SOLUTION (AyaZantour/RagProject) FRAGMENT CROSS-CHECK vs PDF SOURCE DATA\n")
out.write("Each fragment's source and claimed values verified against the actual PDF\n")
out.write("=" * 100 + "\n\n")

summary = []

for qid, query in QUERIES:
    results = engine.query(query, top_k=3)
    exp = EXPECTED[qid]

    out.write("=" * 80 + "\n")
    out.write(f"[{qid}] {query}\n")
    out.write(f"  Expected data: {exp['data_type']}\n")
    out.write("=" * 80 + "\n\n")

    any_relevant = False
    r1_relevant = False
    verified_count = 0

    for rank, r in enumerate(results, 1):
        text = r["text"].replace("\n", " ").strip()
        score = r["score"]
        source = r["source"]

        # Check if this source is relevant to the query
        text_lower = text.lower()
        source_lower = source.lower()
        is_relevant = any(
            kw.lower() in source_lower or kw.lower() in text_lower
            for kw in exp["relevant_products"]
        )

        # Verify key values from the source PDF
        verifications = []
        for val, desc in exp["key_values"]:
            # Check if value appears in the fragment text
            if val.lower() in text_lower:
                # Now verify against the actual PDF
                pdf_v = verify_value(source, val)
                verifications.append((val, desc, "IN FRAGMENT", pdf_v))
            else:
                verifications.append((val, desc, "NOT IN FRAGMENT", "-"))

        has_useful_data = any(v[2] == "IN FRAGMENT" for v in verifications)

        # Determine tag
        if is_relevant and has_useful_data:
            tag = "RELEVANT + DATA PRESENT"
            any_relevant = True
            verified_count += 1
        elif is_relevant:
            tag = "RELEVANT PRODUCT but data not in chunk"
            any_relevant = True
        elif has_useful_data:
            tag = "WRONG PRODUCT but has similar data (potential false positive)"
        else:
            tag = "NOT RELEVANT"

        if rank == 1:
            r1_relevant = is_relevant and has_useful_data

        out.write(f"  R{rank}: score={score:.4f} | source={source}\n")
        out.write(f"       {tag}\n")
        out.write(f"       TEXT: {text[:250]}\n")
        for val, desc, in_frag, pdf_v in verifications:
            if in_frag == "IN FRAGMENT":
                out.write(f"       '{val}' ({desc}): {in_frag} — PDF: {pdf_v}\n")
        out.write("\n")

    # Verdict
    if r1_relevant:
        verdict = "GOOD"
        detail = "R1 is from relevant product AND contains useful data"
    elif any_relevant:
        verdict = "PARTIAL"
        detail = "Relevant product found but not in R1 or data incomplete"
    else:
        verdict = "MISS"
        detail = "No relevant product or data in top-3"

    out.write(f"  >>> VERDICT: {verdict} — {detail}\n\n")
    summary.append((qid, query, verdict, detail, r1_relevant))
    print(f"  {qid}: {verdict} — {detail}")

# Summary
good = sum(1 for _, _, v, _, _ in summary if v == "GOOD")
partial = sum(1 for _, _, v, _, _ in summary if v == "PARTIAL")
miss = sum(1 for _, _, v, _, _ in summary if v == "MISS")
r1_good = sum(1 for _, _, _, _, r1 in summary if r1)

out.write("\n" + "=" * 100 + "\n")
out.write("WINNING SOLUTION — 16-QUERY CROSS-CHECK SUMMARY\n")
out.write("=" * 100 + "\n")

for qid, query, verdict, detail, r1 in summary:
    tag = {"GOOD": "GOOD", "PARTIAL": "PART", "MISS": "MISS"}[verdict]
    out.write(f"  {qid:6s}: [{tag:4s}] R1_useful={str(r1):5s} | {detail}\n")

out.write(f"\n  Good (R1 relevant + data):  {good}/16\n")
out.write(f"  Partial:                     {partial}/16\n")
out.write(f"  Miss:                        {miss}/16\n")
out.write(f"  R1 useful:                   {r1_good}/16\n")

out.close()
print(f"\nResults saved to: {OUT_FILE}")
