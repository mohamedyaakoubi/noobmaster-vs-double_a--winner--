"""
Scalability Benchmark for the Winning Solution (AyaZantour/RagProject).
Tests retrieval on NEW products that were never in the original dataset.

Same queries and ground truth as bench_scalability.py for fair comparison.
"""
import sys, os, shutil, json

# =====================================================================
# STEP 1: Copy scalability PDFs into the winner's enzyme folder
# =====================================================================
SCALE_DIR = r"C:\Users\MSI\Desktop\ARSII\Scalability_data"
ENZYME_DIR = r"C:\Users\MSI\Desktop\sus\RagProject\enzymes-20260228T050712Z-1-001\enzymes"
INDEX_DIR = r"C:\Users\MSI\Desktop\sus\RagProject\index"

print("=" * 80)
print("STEP 1: Copying scalability PDFs into winner's enzyme folder")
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
print(f"  Total scalability PDFs: {len(new_pdfs)}")

# =====================================================================
# STEP 2: Delete existing index so it rebuilds with all PDFs
# =====================================================================
print("\n" + "=" * 80)
print("STEP 2: Removing old index to force rebuild with new PDFs")
print("=" * 80)
for fname in ["enzyme_index.npz", "enzyme_index.json"]:
    fpath = os.path.join(INDEX_DIR, fname)
    if os.path.exists(fpath):
        # Back up first
        backup = fpath + ".bak"
        if not os.path.exists(backup):
            shutil.copy2(fpath, backup)
            print(f"  Backed up: {fname} -> {fname}.bak")
        os.remove(fpath)
        print(f"  Removed: {fname}")

# =====================================================================
# STEP 3: Import the winner's search engine (triggers index rebuild)
# =====================================================================
print("\n" + "=" * 80)
print("STEP 3: Loading winner's search engine (will rebuild index)")
print("=" * 80)

sys.path.insert(0, r"C:\Users\MSI\Desktop\sus\RagProject")
from search_engine import SemanticSearchEngine
engine = SemanticSearchEngine()

# =====================================================================
# QUERIES — same as bench_scalability.py
# =====================================================================
SCALE_QUERIES = [
    ("S-1",  "What is the recommended dosage of GEbake Amyl?"),
    ("S-2",  "What is the optimal pH range for GEbake Amyl?"),
    ("S-3",  "What is the shelf life of GEbake Amyl?"),
    ("S-4",  "What enzymes are contained in Domax SF Bingo Plus?"),
    ("S-5",  "What is the dosage for Domax SF Bingo Plus?"),
    ("S-6",  "What is the recommended dosage for Tigris Gold?"),
    ("S-7",  "What is the ascorbic acid content in Tigris Gold?"),
    ("S-8",  "What is O-TENTIC DURUM and what is it used for?"),
    ("S-9",  "What is the dosage of O-TENTIC DURUM?"),
    ("S-10", "Quelle est la dose recommandée d'acide ascorbique ?"),
]

GROUND_TRUTH = {
    "S-1":  ["20", "100", "ppm"],
    "S-2":  ["5.5", "6.5"],
    "S-3":  ["12"],
    "S-4":  ["xylanase"],
    "S-5":  ["50", "150"],
    "S-6":  ["0.5", "0,5"],
    "S-7":  ["1.8", "2.2", "1,8", "2,2"],
    "S-8":  ["durum", "sourdough", "mediterranean", "levain"],
    "S-9":  ["4"],
    "S-10": ["150", "300"],
}


def check_hit(qid, fragments):
    """Check if any fragment contains the ground-truth keywords."""
    truth = GROUND_TRUTH[qid]
    combined = " ".join(fragments).lower()
    hits = sum(1 for kw in truth if kw.lower() in combined)
    threshold = 2 if len(truth) >= 3 else 1
    return hits >= threshold


# =====================================================================
# STEP 4: Run benchmark
# =====================================================================
print("\n" + "=" * 80)
print("STEP 4: Running scalability benchmark")
print("=" * 80)

lines = []
results_data = []

for qid, query in SCALE_QUERIES:
    results = engine.query(query, top_k=3)
    lines.append(f"\n{'='*80}")
    lines.append(f"[{qid}] {query}")
    lines.append(f"{'='*80}")

    frags = []
    scores = []
    for rank, r in enumerate(results, 1):
        text = r["text"]
        score = r["score"]
        source = r["source"]
        lines.append(f"  R{rank}: score={score:.4f}  source={source}")
        lines.append(f"      TEXT: {text[:300]}")
        frags.append(text)
        scores.append(score)

    if not results:
        lines.append("  NO RESULTS")

    top1 = scores[0] if scores else 0.0
    hit = check_hit(qid, frags)
    results_data.append((qid, query, top1, hit))
    lines.append(f"  >>> HIT={hit}  top1_score={top1:.4f}")
    lines.append("")

# =====================================================================
# STEP 5: Summary
# =====================================================================
lines.append(f"\n{'='*80}")
lines.append("WINNING SOLUTION (Double_A) SCALABILITY SUMMARY")
lines.append(f"{'='*80}")
total_hits = 0
total_score = 0
for qid, query, top1, hit in results_data:
    flag = "OK" if hit else "MISS"
    lines.append(f"  {qid:6s}: score={top1:.4f}  {flag:4s} | {query[:60]}")
    total_hits += int(hit)
    total_score += top1

avg = total_score / len(results_data)
lines.append(f"\n  Hits: {total_hits}/{len(results_data)}")
lines.append(f"  Avg top-1 score: {avg:.4f}")

# Also append comparison with noobmaster
lines.append(f"\n{'='*80}")
lines.append("COMPARISON WITH NOOBMASTER")
lines.append(f"{'='*80}")
lines.append(f"  Noobmaster:       7/10 hits, avg top-1 = 0.6716")
lines.append(f"  Winning Solution: {total_hits}/10 hits, avg top-1 = {avg:.4f}")

output_path = r"C:\Users\MSI\Desktop\ARSII\winner_scale_results.txt"
with open(output_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"\nResults saved to: {output_path}")
print(f"Winning solution: {total_hits}/{len(results_data)} hits, avg={avg:.4f}")
print(f"Noobmaster:       7/10 hits, avg=0.6716")

# =====================================================================
# STEP 6: Restore original index (remove scalability PDFs, rebuild)
# =====================================================================
print(f"\n{'='*80}")
print("STEP 6: Restoring original index from backup")
print(f"{'='*80}")
for fname in ["enzyme_index.npz", "enzyme_index.json"]:
    backup = os.path.join(INDEX_DIR, fname + ".bak")
    fpath = os.path.join(INDEX_DIR, fname)
    if os.path.exists(backup):
        if os.path.exists(fpath):
            os.remove(fpath)
        shutil.move(backup, fpath)
        print(f"  Restored: {fname}")

# Remove scalability PDFs from winner's folder
for f in new_pdfs:
    fpath = os.path.join(ENZYME_DIR, f)
    if os.path.exists(fpath):
        os.remove(fpath)
        print(f"  Removed scalability PDF: {f}")

print("\nDone. Winner's environment restored to original state.")
