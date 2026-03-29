"""
CORRECTED AUDIT: Rerun scalability with ORIGINAL query texts and verify COMP.
Uses the exact same query text as the original tests.
"""
import sys, os

NOOB_RAG_DIR   = r"C:\Users\MSI\Desktop\ARSII\rag"
WINNER_DIR     = r"C:\Users\MSI\Desktop\sus\RagProject"
SCALE_PDF_DIR  = r"C:\Users\MSI\Desktop\ARSII\Scalability_data"
WINNER_ENZ_DIR = os.path.join(WINNER_DIR, "enzymes-20260228T050712Z-1-001", "enzymes")

# Original competition PDF COMP query (exact text)
COMP_QUERY = "Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, xylanase et d'Acide ascorbique ?"

# Original scalability query texts (from noob_scale_results.txt)
QUERIES_SCALE = [
    ("S-1",  "What is the recommended dosage of GEbake Amyl?"),
    ("S-2",  "What is the optimal pH range for GEbake Amyl?"),
    ("S-3",  "What is the shelf life of GEbake Amyl?"),
    ("S-4",  "What enzymes are contained in Domax SF Bingo Plus?"),
    ("S-5",  "What is the dosage for Domax SF Bingo Plus?"),
    ("S-6",  "What is the recommended dosage for Tigris Gold?"),
    ("S-7",  "What is the ascorbic acid content in Tigris Gold?"),
    ("S-8",  "What is O-TENTIC DURUM and what is it used for?"),
    ("S-9",  "What is the dosage of O-TENTIC DURUM?"),
    ("S-10", "Quelle est la dose recommandée d'acide ascorbique en panification ?"),
]

EXPECTED_SCALE = {
    "S-1":  {"relevant_products": ["GEBAKE", "GEbake", "Amyl"], "key_values": ["20", "100", "ppm"]},
    "S-2":  {"relevant_products": ["GEBAKE", "GEbake", "Amyl"], "key_values": ["pH", "5.5", "6.5"]},
    "S-3":  {"relevant_products": ["GEBAKE", "GEbake", "Amyl"], "key_values": ["12", "month"]},
    "S-4":  {"relevant_products": ["Domax", "Bingo"], "key_values": ["xylanase", "maltogenic", "amylase"]},
    "S-5":  {"relevant_products": ["Domax", "Bingo"], "key_values": ["50", "150", "gm", "100"]},
    "S-6":  {"relevant_products": ["Tigris", "Gold"], "key_values": ["0.5", "%"]},
    "S-7":  {"relevant_products": ["Tigris", "Gold"], "key_values": ["ascorbic", "acid"]},
    "S-8":  {"relevant_products": ["O-TENTIC", "DURUM", "O-tentic", "Durum", "datablad"], "key_values": ["sourdough", "Mediterranean"]},
    "S-9":  {"relevant_products": ["O-TENTIC", "DURUM", "O-tentic", "Durum", "datablad"], "key_values": ["4", "%", "flour"]},
    "S-10": {"relevant_products": ["ascorbique", "acide", "ascorbic"], "key_values": ["20", "60", "ppm"]},
}


def crosscheck(qid, text, source, expected_dict):
    exp = expected_dict.get(qid)
    if not exp:
        return "N/A"
    t_lower = text.lower()
    s_lower = source.lower() if source else ""
    relevant = any(p.lower() in s_lower or p.lower() in t_lower for p in exp["relevant_products"])
    kv = exp["key_values"]
    found_kv = sum(1 for v in kv if v.lower() in t_lower)
    if relevant and found_kv >= 1:
        return "GOOD"
    elif relevant:
        return "PARTIAL"
    else:
        return "MISS"


# ═══════════════════════════════════════════════════════════════════
# 1. VERIFY COMP QUERY ON WINNER (exact competition PDF text)
# ═══════════════════════════════════════════════════════════════════
sys.path.insert(0, WINNER_DIR)
from search_engine import SemanticSearchEngine
engine = SemanticSearchEngine()

print("=" * 80)
print("COMP QUERY VERIFICATION (exact competition PDF text)")
print("=" * 80)
r = engine.query(COMP_QUERY, top_k=3)
print(f"  Query: {COMP_QUERY}")
print(f"  R1 score: {r[0]['score']:.4f}  src={r[0]['source']}")
print(f"  R1 text:  {r[0]['text'][:200]}")
print()

# Also test the audit variant
audit_comp = "Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, de xylanase et d'acide ascorbique ?"
r2 = engine.query(audit_comp, top_k=3)
print(f"  Audit variant: {audit_comp}")
print(f"  R1 score: {r2[0]['score']:.4f}  src={r2[0]['source']}")
print()


# ═══════════════════════════════════════════════════════════════════
# 2. NOOBMASTER SCALABILITY (original queries, all data present)
# ═══════════════════════════════════════════════════════════════════
sys.path.insert(0, NOOB_RAG_DIR)
saved_dir = os.getcwd()
os.chdir(NOOB_RAG_DIR)
os.environ.update({"DB_HOST": "localhost", "DB_PORT": "5432", "DB_NAME": "ragdb", "DB_USER": "rag", "DB_PASSWORD": "ragpassword"})

import importlib
if "services.search_service" in sys.modules:
    del sys.modules["services.search_service"]
if "services.embedding_service" in sys.modules:
    del sys.modules["services.embedding_service"]
from services.search_service import search

print("=" * 80)
print("NOOBMASTER SCALABILITY — ORIGINAL QUERY TEXTS")
print("=" * 80)

noob_scale = []
for qid, q in QUERIES_SCALE:
    results = search(q)
    score = results[0]["score"] if results else 0.0
    txt = results[0]["texte"].replace("\n", " ").strip() if results else "NO RESULTS"
    verdict = crosscheck(qid, txt, "", EXPECTED_SCALE)
    noob_scale.append((qid, score, verdict, q))
    print(f"  {qid:5s}: {score:.4f}  [{verdict:7s}]  | {q}")
    print(f"         text: {txt[:200]}")

n_good = sum(1 for _, _, v, _ in noob_scale if v == "GOOD")
n_part = sum(1 for _, _, v, _ in noob_scale if v == "PARTIAL")
n_miss = sum(1 for _, _, v, _ in noob_scale if v == "MISS")
print(f"\n  Full: {n_good}/10  Partial: {n_part}/10  Miss: {n_miss}/10")

os.chdir(saved_dir)


# ═══════════════════════════════════════════════════════════════════
# 3. WINNER SCALABILITY — rebuild index with scale PDFs, run queries
# ═══════════════════════════════════════════════════════════════════
import shutil

idx_json = os.path.join(WINNER_DIR, "index", "enzyme_index.json")
idx_npz = os.path.join(WINNER_DIR, "index", "enzyme_index.npz")

# Backup originals
shutil.copy2(idx_json, idx_json + "_orig2")
shutil.copy2(idx_npz, idx_npz + "_orig2")

# Copy scalability PDFs to winner's enzymes folder
scale_pdfs = [f for f in os.listdir(SCALE_PDF_DIR) if f.lower().endswith(".pdf")]
for pdf in scale_pdfs:
    shutil.copy2(os.path.join(SCALE_PDF_DIR, pdf), os.path.join(WINNER_ENZ_DIR, pdf))
print(f"\n[WINNER] Added {len(scale_pdfs)} scalability PDFs to enzymes folder")

# Rebuild winner index
from pdf_loader import load_all_pdfs
from chunker import chunk_documents
from vector_store import VectorStore

docs = load_all_pdfs(WINNER_ENZ_DIR)
chunks = chunk_documents(docs)
vs = VectorStore()
vs.build_index(chunks)
vs.save(os.path.join(WINNER_DIR, "index", "enzyme_index"))
print(f"[WINNER] Rebuilt index: {len(vs.metadata)} vectors")

# Reload engine
importlib.reload(sys.modules.get("search_engine", sys.modules.get("search_engine")))
from search_engine import SemanticSearchEngine as SE2
engine2 = SE2()

print(f"\n{'=' * 80}")
print("WINNER SCALABILITY — ORIGINAL QUERY TEXTS")
print("=" * 80)

win_scale = []
for qid, q in QUERIES_SCALE:
    results = engine2.query(q, top_k=3)
    score = results[0]["score"] if results else 0.0
    txt = results[0]["text"].replace("\n", " ").strip() if results else "NO RESULTS"
    src = results[0]["source"] if results else ""
    verdict = crosscheck(qid, txt, src, EXPECTED_SCALE)
    win_scale.append((qid, score, verdict, src, q))
    print(f"  {qid:5s}: {score:.4f}  [{verdict:7s}]  src={src[:40]}  | {q}")
    print(f"         text: {txt[:200]}")

w_good = sum(1 for _, _, v, _, _ in win_scale if v == "GOOD")
w_part = sum(1 for _, _, v, _, _ in win_scale if v == "PARTIAL")
w_miss = sum(1 for _, _, v, _, _ in win_scale if v == "MISS")
print(f"\n  Full: {w_good}/10  Partial: {w_part}/10  Miss: {w_miss}/10")

# Cleanup: remove scale PDFs, restore original index
for pdf in scale_pdfs:
    p = os.path.join(WINNER_ENZ_DIR, pdf)
    if os.path.exists(p):
        os.remove(p)
shutil.copy2(idx_json + "_orig2", idx_json)
shutil.copy2(idx_npz + "_orig2", idx_npz)
os.remove(idx_json + "_orig2")
os.remove(idx_npz + "_orig2")
print("[WINNER] Cleaned up: removed scale PDFs, restored original index")

# ═══════════════════════════════════════════════════════════════════
# COMPARISON
# ═══════════════════════════════════════════════════════════════════
print(f"\n{'#' * 80}")
print("CORRECTED SCALABILITY COMPARISON")
print(f"{'#' * 80}")
print(f"{'Query':10s}  {'Noob':10s}  {'Winner':10s}")
print("-" * 35)
for i in range(10):
    nq, ns, nv, _ = noob_scale[i]
    wq, ws, wv, wsrc, _ = win_scale[i]
    print(f"{nq:10s}  {nv:10s}  {wv:10s}")
print(f"\n  Noobmaster: GOOD={n_good}/10 PARTIAL={n_part}/10 MISS={n_miss}/10")
print(f"  Winner:     GOOD={w_good}/10 PARTIAL={w_part}/10 MISS={w_miss}/10")
