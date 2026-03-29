"""
Run all 16 queries against noobmaster's DB and save exact fragment text.
"""
import sys, os
sys.path.insert(0, r"C:\Users\MSI\Desktop\ARSII\rag")
os.chdir(r"C:\Users\MSI\Desktop\ARSII\rag")

# Set env vars for noobmaster's DB
os.environ["DB_HOST"] = "localhost"
os.environ["DB_PORT"] = "5432"
os.environ["DB_NAME"] = "ragdb"
os.environ["DB_USER"] = "rag"
os.environ["DB_PASSWORD"] = "ragpassword"

from services.search_service import search

QUERIES = [
    ("COMP", "Ameliorant de panification : quelles sont les quantites recommandees d'alpha-amylase, de xylanase et d'acide ascorbique ?"),
    ("FR-1", "Quel dosage de lipase pour la panification ?"),
    ("FR-2", "Quel dosage de xylanase en boulangerie ?"),
    ("FR-3", "A quoi sert l'acide ascorbique en boulangerie ?"),
    ("FR-4", "Quel est l'effet de la xylanase sur le volume du pain ?"),
    ("EN-1", "What is the recommended dosage of alpha-amylase for bread?"),
    ("U-1",  "What are the storage conditions for BVZyme AF110?"),
    ("U-2",  "Quelle est la dose recommandee de transglutaminase ?"),
    ("U-3",  "Does BVZyme contain allergens?"),
    ("U-4",  "What is the optimal pH for xylanase activity?"),
    ("U-5",  "How does lipase improve bread texture?"),
    ("U-6",  "What is the shelf life of BVZyme enzymes?"),
    ("U-7",  "Quelle est l'activite enzymatique de l'alpha-amylase ?"),
    ("U-8",  "What is the microbial source of BVZyme xylanase?"),
    ("U-9",  "How to combine alpha-amylase and xylanase for bread?"),
    ("U-10", "What packaging is used for BVZyme products?"),
]

out = open(r"C:\Users\MSI\Desktop\ARSII\noobmaster_results.txt", "w", encoding="utf-8")

for tag, q in QUERIES:
    print(f"[{tag}] querying...")
    results = search(q)
    out.write(f"\n{'='*80}\n")
    out.write(f"[{tag}] {q}\n")
    out.write(f"{'='*80}\n")
    for i, r in enumerate(results, 1):
        out.write(f"  R{i}: score={r['score']:.4f}\n")
        out.write(f"      TEXT: {r['texte'][:400]}\n")
    out.write("\n")

out.close()
print("Done -> noobmaster_results.txt")
