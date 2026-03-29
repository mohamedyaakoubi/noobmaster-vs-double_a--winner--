"""
FULL AUDIT: Rerun ALL benchmarks for both noobmaster and winner.
Differentiates between original (non-scalable) and scaled data states.

Phase 1: 16-query benchmark on ORIGINAL DATA ONLY
  - noobmaster: temporarily remove scalability doc_ids (27,28,29,40,41)
  - winner: index already has 35 original PDFs (176 vectors)

Phase 2: Scalability benchmark on ORIGINAL + SCALABILITY DATA
  - noobmaster: restore scalability embeddings
  - winner: rebuild index with scalability PDFs added

Phase 3: Cross-check verification for all results against source PDFs
"""
import sys, os, json, time, datetime

# ── Paths ────────────────────────────────────────────────────────────────
NOOB_RAG_DIR   = r"C:\Users\MSI\Desktop\ARSII\rag"
WINNER_DIR     = r"C:\Users\MSI\Desktop\sus\RagProject"
ARSII_DIR      = r"C:\Users\MSI\Desktop\ARSII"
SCALE_PDF_DIR  = r"C:\Users\MSI\Desktop\ARSII\Scalability_data"
NOOB_PDF_DIR   = r"C:\Users\MSI\Desktop\ARSII\rag\data_pdf"
WINNER_ENZ_DIR = os.path.join(WINNER_DIR, "enzymes-20260228T050712Z-1-001", "enzymes")
OUTPUT_FILE    = os.path.join(ARSII_DIR, "audit_full_results.txt")

# ── Scalability doc IDs in noobmaster's DB ───────────────────────────────
SCALE_DOC_IDS = (27, 28, 29, 40, 41)

# ── Standard 16 queries (with proper accents for fair comparison) ────────
QUERIES_16 = [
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

# ── Scalability queries (10 queries on unseen products) ──────────────────
QUERIES_SCALE = [
    ("S-1",  "What is the recommended dosage of GEbake Amyl?"),
    ("S-2",  "What is the optimal pH for GEbake Amyl?"),
    ("S-3",  "What is the shelf life of GEbake Amyl?"),
    ("S-4",  "What enzymes are in Domax SF Bingo Plus?"),
    ("S-5",  "What is the recommended dosage of Domax SF Bingo Plus?"),
    ("S-6",  "What is the recommended dosage of Tigris Gold?"),
    ("S-7",  "Does Tigris Gold contain ascorbic acid?"),
    ("S-8",  "What is the purpose of O-TENTIC DURUM?"),
    ("S-9",  "What is the recommended dosage of O-TENTIC DURUM?"),
    ("S-10", "Quelle est la dose recommandée d'acide ascorbique en panification ?"),
]

# ── Expected ground truth for cross-check ────────────────────────────────
EXPECTED_16 = {
    "COMP": {"relevant_products": ["AF330", "AF110", "AF220", "HCF", "ascorbique"], "data_type": "dosage", "key_values": ["2-10", "ppm", "xylanase", "ascorbique"]},
    "FR-1": {"relevant_products": ["L MAX", "L55", "L65", "lipase"], "data_type": "dosage", "key_values": ["ppm", "lipase"]},
    "FR-2": {"relevant_products": ["HCF", "HCB", "xylanase"], "data_type": "dosage", "key_values": ["ppm", "xylanase"]},
    "FR-3": {"relevant_products": ["ascorbique", "acide"], "data_type": "function", "key_values": ["oxydant", "gluten", "volume"]},
    "FR-4": {"relevant_products": ["HCF", "HCB", "xylanase"], "data_type": "effect", "key_values": ["volume", "extensib", "oven spring"]},
    "EN-1": {"relevant_products": ["AF330", "AF110", "AF220", "amylase"], "data_type": "dosage", "key_values": ["2-10", "ppm"]},
    "U-1":  {"relevant_products": ["AF110"], "data_type": "storage", "key_values": ["cool", "dry", "20"]},
    "U-2":  {"relevant_products": ["TG MAX", "TG881", "TG883", "transglutaminase"], "data_type": "dosage", "key_values": ["ppm"]},
    "U-3":  {"relevant_products": ["BVZyme", "allergen"], "data_type": "allergen", "key_values": ["allergen", "gluten"]},
    "U-4":  {"relevant_products": ["HCF", "HCB", "xylanase"], "data_type": "pH", "key_values": ["pH"]},
    "U-5":  {"relevant_products": ["L MAX", "L55", "L65", "lipase"], "data_type": "effect", "key_values": ["crumb", "texture", "volume"]},
    "U-6":  {"relevant_products": ["BVZyme", "FRESH", "SOFT"], "data_type": "shelf_life", "key_values": ["24", "month", "shelf"]},
    "U-7":  {"relevant_products": ["AF330", "AF110", "AF220", "amylase"], "data_type": "activity", "key_values": ["SKB", "FAU", "activity"]},
    "U-8":  {"relevant_products": ["HCF", "HCB", "xylanase"], "data_type": "source", "key_values": ["aspergillus", "bacillus", "fungal"]},
    "U-9":  {"relevant_products": ["HCF", "AF", "amylase", "xylanase"], "data_type": "combination", "key_values": ["xylanase", "amylase"]},
    "U-10": {"relevant_products": ["BVZyme", "carton", "25"], "data_type": "packaging", "key_values": ["carton", "25 kg", "packaging", "box"]},
}

EXPECTED_SCALE = {
    "S-1":  {"relevant_products": ["GEBAKE", "GEbake", "Amyl"], "key_values": ["20", "100", "ppm"]},
    "S-2":  {"relevant_products": ["GEBAKE", "GEbake", "Amyl"], "key_values": ["pH", "5.5", "6.5"]},
    "S-3":  {"relevant_products": ["GEBAKE", "GEbake", "Amyl"], "key_values": ["12", "month"]},
    "S-4":  {"relevant_products": ["Domax", "Bingo"], "key_values": ["xylanase", "maltogenic", "amylase"]},
    "S-5":  {"relevant_products": ["Domax", "Bingo"], "key_values": ["50", "150", "gm", "100"]},
    "S-6":  {"relevant_products": ["Tigris", "Gold"], "key_values": ["0.5", "%"]},
    "S-7":  {"relevant_products": ["Tigris", "Gold"], "key_values": ["ascorbic", "acid"]},
    "S-8":  {"relevant_products": ["O-TENTIC", "DURUM"], "key_values": ["sourdough", "Mediterranean"]},
    "S-9":  {"relevant_products": ["O-TENTIC", "DURUM"], "key_values": ["4", "%", "flour"]},
    "S-10": {"relevant_products": ["ascorbique", "acide", "ascorbic"], "key_values": ["20", "60", "ppm"]},
}


def log(msg):
    print(msg)
    LOG_LINES.append(msg)


LOG_LINES = []


def crosscheck_result(qid, text, source, expected_dict):
    """Check if fragment is relevant + contains expected data."""
    exp = expected_dict.get(qid)
    if not exp:
        return "N/A", False
    
    t_lower = text.lower()
    s_lower = source.lower() if source else ""
    
    # Check if source PDF is relevant
    relevant = any(p.lower() in s_lower or p.lower() in t_lower 
                    for p in exp["relevant_products"])
    
    # Check if key values present
    kv = exp["key_values"]
    found_kv = sum(1 for v in kv if v.lower() in t_lower)
    
    if relevant and found_kv >= 1:
        return "GOOD", True
    elif relevant:
        return "PARTIAL", False
    else:
        return "MISS", False


# ═════════════════════════════════════════════════════════════════════════
# PHASE 1: 16-QUERY BENCHMARK — ORIGINAL DATA ONLY
# ═════════════════════════════════════════════════════════════════════════

def run_noobmaster_16q():
    """Run 16 queries on noobmaster with scalability data temporarily removed."""
    import psycopg2
    
    conn = psycopg2.connect(
        host="localhost", port=5432, dbname="ragdb",
        user="rag", password="ragpassword"
    )
    cur = conn.cursor()
    
    # Count before
    cur.execute("SELECT count(*) FROM embeddings")
    total_before = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM embeddings WHERE id_document IN %s", (SCALE_DOC_IDS,))
    scale_count = cur.fetchone()[0]
    
    log(f"\n[NOOBMASTER] DB state: {total_before} total embeddings, {scale_count} from scalability docs")
    log(f"[NOOBMASTER] Temporarily removing scalability doc_ids {SCALE_DOC_IDS}...")
    
    # Backup scalability embeddings to temp table
    cur.execute("DROP TABLE IF EXISTS _scale_backup")
    cur.execute("CREATE TABLE _scale_backup AS SELECT * FROM embeddings WHERE id_document IN %s", (SCALE_DOC_IDS,))
    cur.execute("DELETE FROM embeddings WHERE id_document IN %s", (SCALE_DOC_IDS,))
    conn.commit()
    
    cur.execute("SELECT count(*) FROM embeddings")
    total_after = cur.fetchone()[0]
    cur.execute("SELECT count(DISTINCT id_document) FROM embeddings")
    doc_count = cur.fetchone()[0]
    log(f"[NOOBMASTER] After removal: {total_after} embeddings, {doc_count} documents (original only)")
    conn.close()
    
    # Now run the benchmark through the actual search service
    sys.path.insert(0, NOOB_RAG_DIR)
    saved_dir = os.getcwd()
    os.chdir(NOOB_RAG_DIR)
    os.environ["DB_HOST"] = "localhost"
    os.environ["DB_PORT"] = "5432"
    os.environ["DB_NAME"] = "ragdb"
    os.environ["DB_USER"] = "rag"
    os.environ["DB_PASSWORD"] = "ragpassword"
    
    from services.search_service import search
    
    log(f"\n{'='*100}")
    log(f"PHASE 1A: NOOBMASTER — 16-QUERY BENCHMARK (ORIGINAL DATA ONLY, {total_after} embeddings)")
    log(f"{'='*100}")
    
    noob_results = []
    for qid, query in QUERIES_16:
        results = search(query)
        top1_score = results[0]["score"] if results else 0.0
        r1_text = results[0]["texte"].replace("\n", " ").strip()[:300] if results else "NO RESULTS"
        
        # Cross-check R1
        verdict, r1_useful = crosscheck_result(qid, r1_text, "", EXPECTED_16)
        
        noob_results.append({
            "qid": qid, "query": query, "score": top1_score,
            "text": r1_text, "verdict": verdict, "r1_useful": r1_useful,
            "all_results": results[:3]
        })
        log(f"  {qid:6s}: {top1_score:.4f}  [{verdict:4s}]  | {query[:65]}")
    
    avg = sum(r["score"] for r in noob_results) / len(noob_results)
    good = sum(1 for r in noob_results if r["verdict"] == "GOOD")
    partial = sum(1 for r in noob_results if r["verdict"] == "PARTIAL")
    miss = sum(1 for r in noob_results if r["verdict"] == "MISS")
    log(f"\n  Average top-1: {avg:.4f}")
    log(f"  GOOD: {good}/16  PARTIAL: {partial}/16  MISS: {miss}/16")
    
    os.chdir(saved_dir)
    return noob_results, avg


def restore_noobmaster_scale():
    """Restore scalability embeddings from backup."""
    import psycopg2
    conn = psycopg2.connect(
        host="localhost", port=5432, dbname="ragdb",
        user="rag", password="ragpassword"
    )
    cur = conn.cursor()
    cur.execute("INSERT INTO embeddings SELECT * FROM _scale_backup")
    cur.execute("DROP TABLE _scale_backup")
    conn.commit()
    cur.execute("SELECT count(*) FROM embeddings")
    total = cur.fetchone()[0]
    cur.execute("SELECT count(DISTINCT id_document) FROM embeddings")
    docs = cur.fetchone()[0]
    log(f"[NOOBMASTER] Restored scalability data: {total} embeddings, {docs} documents")
    conn.close()


def run_winner_16q():
    """Run 16 queries on winner (index already has original 35 PDFs only)."""
    sys.path.insert(0, WINNER_DIR)
    from search_engine import SemanticSearchEngine
    engine = SemanticSearchEngine()
    
    n_vecs = len(engine.vector_store.metadata)
    log(f"\n{'='*100}")
    log(f"PHASE 1B: WINNER — 16-QUERY BENCHMARK (ORIGINAL DATA ONLY, {n_vecs} vectors)")
    log(f"{'='*100}")
    
    winner_results = []
    for qid, query in QUERIES_16:
        results = engine.query(query, top_k=3)
        top1_score = results[0]["score"] if results else 0.0
        top1_text = results[0]["text"].replace("\n", " ").strip()[:300] if results else "NO RESULTS"
        top1_source = results[0]["source"] if results else ""
        
        verdict, r1_useful = crosscheck_result(qid, top1_text, top1_source, EXPECTED_16)
        
        winner_results.append({
            "qid": qid, "query": query, "score": top1_score,
            "text": top1_text, "source": top1_source,
            "verdict": verdict, "r1_useful": r1_useful,
            "all_results": results[:3]
        })
        log(f"  {qid:6s}: {top1_score:.4f}  [{verdict:4s}]  src={top1_source[:40]}  | {query[:50]}")
    
    avg = sum(r["score"] for r in winner_results) / len(winner_results)
    good = sum(1 for r in winner_results if r["verdict"] == "GOOD")
    partial = sum(1 for r in winner_results if r["verdict"] == "PARTIAL")
    miss = sum(1 for r in winner_results if r["verdict"] == "MISS")
    log(f"\n  Average top-1: {avg:.4f}")
    log(f"  GOOD: {good}/16  PARTIAL: {partial}/16  MISS: {miss}/16")
    
    return winner_results, avg


# ═════════════════════════════════════════════════════════════════════════
# PHASE 2: SCALABILITY — WITH ALL DATA (ORIGINAL + SCALABILITY)
# ═════════════════════════════════════════════════════════════════════════

def run_noobmaster_scale():
    """Run scalability queries on noobmaster (all data including scalability PDFs)."""
    sys.path.insert(0, NOOB_RAG_DIR)
    saved_dir = os.getcwd()
    os.chdir(NOOB_RAG_DIR)
    
    import importlib
    import services.search_service as ss
    importlib.reload(ss)
    from services.search_service import search
    
    import psycopg2
    conn = psycopg2.connect(host="localhost", port=5432, dbname="ragdb", user="rag", password="ragpassword")
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM embeddings")
    total = cur.fetchone()[0]
    cur.execute("SELECT count(DISTINCT id_document) FROM embeddings")
    docs = cur.fetchone()[0]
    conn.close()
    
    log(f"\n{'='*100}")
    log(f"PHASE 2A: NOOBMASTER — SCALABILITY BENCHMARK ({total} embeddings, {docs} documents)")
    log(f"{'='*100}")
    
    noob_scale = []
    for qid, query in QUERIES_SCALE:
        results = search(query)
        top1_score = results[0]["score"] if results else 0.0
        r1_text = results[0]["texte"].replace("\n", " ").strip()[:300] if results else "NO RESULTS"
        
        verdict, r1_useful = crosscheck_result(qid, r1_text, "", EXPECTED_SCALE)
        
        noob_scale.append({
            "qid": qid, "query": query, "score": top1_score,
            "text": r1_text, "verdict": verdict, "r1_useful": r1_useful,
            "all_results": results[:3]
        })
        log(f"  {qid:5s}: {top1_score:.4f}  [{verdict:4s}]  | {query[:65]}")
    
    full = sum(1 for r in noob_scale if r["verdict"] == "GOOD")
    partial = sum(1 for r in noob_scale if r["verdict"] == "PARTIAL")
    miss = sum(1 for r in noob_scale if r["verdict"] == "MISS")
    r1_correct = sum(1 for r in noob_scale if r["verdict"] in ("GOOD","PARTIAL"))
    log(f"\n  Full hits: {full}/10  Partial: {partial}/10  Miss: {miss}/10  R1 relevant: {r1_correct}/10")
    
    os.chdir(saved_dir)
    return noob_scale


def run_winner_scale():
    """Run scalability queries on winner — must rebuild index with scalability PDFs."""
    import shutil
    
    # Copy scalability PDFs to winner's enzymes folder
    scale_pdfs = [
        "GEBAKE-Amyl-TDS.pdf",
        "TDS-Domax-SF-Bingo-Plus_RV01.pdf",
        "Tigris Gold 0.5 Improver PF 12.5kg.pdf",
        "fiche_technique_acide_ascorbique.pdf",
        "20130104095659_Autorisation_des_additifs.pdf",
        "datablad_378600.pdf",
    ]
    
    added = []
    for pdf in scale_pdfs:
        src = os.path.join(SCALE_PDF_DIR, pdf)
        dst = os.path.join(WINNER_ENZ_DIR, pdf)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            added.append(pdf)
    
    log(f"\n[WINNER] Added {len(added)} scalability PDFs to enzymes folder")
    
    # Backup original index files
    import shutil as sh
    idx_base = os.path.join(WINNER_DIR, "index", "enzyme_index")
    sh.copy2(f"{idx_base}.json", f"{idx_base}_orig.json")
    sh.copy2(f"{idx_base}.npz", f"{idx_base}_orig.npz")
    
    # Rebuild the winner's index with new PDFs
    sys.path.insert(0, WINNER_DIR)
    saved_dir = os.getcwd()
    os.chdir(WINNER_DIR)
    
    from pdf_loader import load_all_pdfs
    from chunker import chunk_documents
    
    import importlib
    if "vector_store" in sys.modules:
        importlib.reload(sys.modules["vector_store"])
    
    from vector_store import VectorStore
    
    docs = load_all_pdfs(WINNER_ENZ_DIR)
    chunks = chunk_documents(docs)
    vs = VectorStore()
    vs.build_index(chunks)
    vs.save(idx_base)
    
    # Reload search engine with new index
    if "search_engine" in sys.modules:
        importlib.reload(sys.modules["search_engine"])
    from search_engine import SemanticSearchEngine
    engine = SemanticSearchEngine()
    
    n_vecs = len(engine.vector_store.metadata)
    log(f"[WINNER] Rebuilt index: {n_vecs} vectors (was 176)")
    
    log(f"\n{'='*100}")
    log(f"PHASE 2B: WINNER — SCALABILITY BENCHMARK ({n_vecs} vectors)")
    log(f"{'='*100}")
    
    winner_scale = []
    for qid, query in QUERIES_SCALE:
        results = engine.query(query, top_k=3)
        top1_score = results[0]["score"] if results else 0.0
        top1_text = results[0]["text"].replace("\n", " ").strip()[:300] if results else "NO RESULTS"
        top1_source = results[0]["source"] if results else ""
        
        verdict, r1_useful = crosscheck_result(qid, top1_text, top1_source, EXPECTED_SCALE)
        
        winner_scale.append({
            "qid": qid, "query": query, "score": top1_score,
            "text": top1_text, "source": top1_source,
            "verdict": verdict, "r1_useful": r1_useful,
            "all_results": results[:3]
        })
        log(f"  {qid:5s}: {top1_score:.4f}  [{verdict:4s}]  src={top1_source[:40]}  | {query[:50]}")
    
    full = sum(1 for r in winner_scale if r["verdict"] == "GOOD")
    partial = sum(1 for r in winner_scale if r["verdict"] == "PARTIAL")
    miss = sum(1 for r in winner_scale if r["verdict"] == "MISS")
    r1_correct = sum(1 for r in winner_scale if r["verdict"] in ("GOOD","PARTIAL"))
    log(f"\n  Full hits: {full}/10  Partial: {partial}/10  Miss: {miss}/10  R1 relevant: {r1_correct}/10")
    
    # Clean up: remove scalability PDFs from winner's folder
    for pdf in added:
        dst = os.path.join(WINNER_ENZ_DIR, pdf)
        if os.path.exists(dst):
            os.remove(dst)
    
    # Restore original index files
    sh.copy2(f"{idx_base}_orig.json", f"{idx_base}.json")
    sh.copy2(f"{idx_base}_orig.npz", f"{idx_base}.npz")
    os.remove(f"{idx_base}_orig.json")
    os.remove(f"{idx_base}_orig.npz")
    log(f"[WINNER] Cleaned up: removed scalability PDFs, restored original index")
    
    os.chdir(saved_dir)
    return winner_scale


# ═════════════════════════════════════════════════════════════════════════
# MAIN
# ═════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    start = time.time()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    log(f"{'#'*100}")
    log(f"FULL AUDIT — {ts}")
    log(f"{'#'*100}")
    
    # ── Phase 1A: Noobmaster 16-query (original data only) ───────────
    noob_16, noob_avg = run_noobmaster_16q()
    
    # ── Phase 1B: Winner 16-query (already original only) ────────────
    winner_16, winner_avg = run_winner_16q()
    
    # ── Restore noobmaster scalability data ──────────────────────────
    restore_noobmaster_scale()
    
    # ── Phase 2A: Noobmaster scalability ─────────────────────────────
    noob_scale = run_noobmaster_scale()
    
    # ── Phase 2B: Winner scalability ─────────────────────────────────
    winner_scale = run_winner_scale()
    
    # ═════════════════════════════════════════════════════════════════
    # FINAL COMPARISON TABLE
    # ═════════════════════════════════════════════════════════════════
    log(f"\n{'#'*100}")
    log(f"AUDIT COMPARISON SUMMARY")
    log(f"{'#'*100}")
    
    log(f"\n{'='*80}")
    log(f"16-QUERY BENCHMARK (ORIGINAL DATA ONLY)")
    log(f"{'='*80}")
    log(f"{'Query':8s} {'Noob Score':>12s} {'Winner Score':>14s} {'Delta':>10s} {'Noob Verdict':>14s} {'Winner Verdict':>16s}")
    log(f"{'-'*80}")
    
    for n, w in zip(noob_16, winner_16):
        delta = n["score"] - w["score"]
        log(f"{n['qid']:8s} {n['score']:12.4f} {w['score']:14.4f} {delta:+10.4f} {n['verdict']:>14s} {w['verdict']:>16s}")
    
    n_avg = sum(r["score"] for r in noob_16) / len(noob_16)
    w_avg = sum(r["score"] for r in winner_16) / len(winner_16)
    log(f"{'-'*80}")
    log(f"{'AVG':8s} {n_avg:12.4f} {w_avg:14.4f} {n_avg - w_avg:+10.4f}")
    
    n_good = sum(1 for r in noob_16 if r["verdict"] == "GOOD")
    n_part = sum(1 for r in noob_16 if r["verdict"] == "PARTIAL")
    n_miss = sum(1 for r in noob_16 if r["verdict"] == "MISS")
    w_good = sum(1 for r in winner_16 if r["verdict"] == "GOOD")
    w_part = sum(1 for r in winner_16 if r["verdict"] == "PARTIAL")
    w_miss = sum(1 for r in winner_16 if r["verdict"] == "MISS")
    log(f"\n  Noobmaster: GOOD={n_good}/16 PARTIAL={n_part}/16 MISS={n_miss}/16")
    log(f"  Winner:     GOOD={w_good}/16 PARTIAL={w_part}/16 MISS={w_miss}/16")
    
    log(f"\n{'='*80}")
    log(f"SCALABILITY BENCHMARK (ORIGINAL + SCALABILITY DATA)")
    log(f"{'='*80}")
    log(f"{'Query':8s} {'Noob Verdict':>14s} {'Winner Verdict':>16s}")
    log(f"{'-'*45}")
    
    for n, w in zip(noob_scale, winner_scale):
        log(f"{n['qid']:8s} {n['verdict']:>14s} {w['verdict']:>16s}")
    
    ns_good = sum(1 for r in noob_scale if r["verdict"] == "GOOD")
    ns_part = sum(1 for r in noob_scale if r["verdict"] == "PARTIAL")
    ns_miss = sum(1 for r in noob_scale if r["verdict"] == "MISS")
    ws_good = sum(1 for r in winner_scale if r["verdict"] == "GOOD")
    ws_part = sum(1 for r in winner_scale if r["verdict"] == "PARTIAL")
    ws_miss = sum(1 for r in winner_scale if r["verdict"] == "MISS")
    log(f"\n  Noobmaster: GOOD={ns_good}/10 PARTIAL={ns_part}/10 MISS={ns_miss}/10")
    log(f"  Winner:     GOOD={ws_good}/10 PARTIAL={ws_part}/10 MISS={ws_miss}/10")
    
    elapsed = time.time() - start
    log(f"\nTotal audit time: {elapsed:.1f}s")
    
    # Write output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(LOG_LINES))
    
    print(f"\n✓ Full audit saved to {OUTPUT_FILE}")
