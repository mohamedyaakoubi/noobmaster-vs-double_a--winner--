"""
Benchmark the Winning Solution (AyaZantour/RagProject) against the standard
16-query test battery. Same methodology as bench_atm.py and bench_emgam.py.

Uses their SemanticSearchEngine.query() directly.
Returns: score, source PDF, and fragment text for each R1-R3.
"""
import sys, os

# Add winner's repo to path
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

OUTPUT_FILE = r"C:\Users\MSI\Desktop\ARSII\winner_results.txt"

lines = []
lines.append("=" * 100)
lines.append("WINNING SOLUTION (AyaZantour/RagProject) — 16-query benchmark")
lines.append("Same queries used for noobmaster, RAG_A.T.M, and Emgam")
lines.append("=" * 100)

summary_data = []

for qid, query in QUERIES:
    results = engine.query(query, top_k=3)
    lines.append(f"\n{'='*80}")
    lines.append(f"[{qid}] {query}")
    lines.append(f"{'='*80}")

    scores = []
    for rank, r in enumerate(results, 1):
        text = r["text"].replace("\n", " ").strip()
        score = r["score"]
        source = r["source"]
        lines.append(f"  R{rank}: score={score:.4f}  source={source}")
        lines.append(f"      TEXT: {text[:300]}")
        scores.append(score)

    if not results:
        lines.append("  NO RESULTS")

    top1 = scores[0] if scores else 0.0
    summary_data.append((qid, query, top1))
    lines.append("")

# Summary
lines.append(f"\n{'='*100}")
lines.append("SUMMARY")
lines.append(f"{'='*100}")

total = 0
for qid, query, top1 in summary_data:
    lines.append(f"  {qid:6s}: {top1:.4f}  | {query[:65]}")
    total += top1

avg = total / len(summary_data)
lines.append(f"\n  Average top-1 score: {avg:.4f}")
lines.append(f"  Total queries: {len(summary_data)}")

text = "\n".join(lines)
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(text)

print(text)
print(f"\nResults saved to: {OUTPUT_FILE}")
