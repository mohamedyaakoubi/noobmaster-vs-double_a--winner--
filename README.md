# Noobmaster vs Winner — RAG Challenge Forensic Comparison

Independent technical comparison between **Noobmaster** (team mohamedyaakoubi) and **Double_A** (team AyaZantour), the declared winner of the ARSII × Rose Blanche Group RAG Challenge (February 2026).

This repository documents the forensic analysis showing the winning solution does not use the mandatory PostgreSQL database while scoring lower on every retrieval and answer-quality metric.

## Key Findings

| Metric | Noobmaster | Double_A (Winner) |
|---|---|---|
| PostgreSQL + pgvector | Yes | **No** (NumPy .npz + JSON) |
| Avg cosine similarity (16 queries) | **0.7695** | 0.5480 |
| Answer helpfulness (16q) | **14/16 GOOD, 0 MISS** | 4/16 GOOD, 5 MISS |
| Scalability (unseen products)* | **5/10 full hits, 0 miss** | 1/10 full hit, 3 miss |

\* Scalability was not a stated competition requirement — included as additional context, not scored.

> **Note:** Initial helpfulness numbers came from an automated keyword-matching crosscheck, which inflated the winner's results (e.g., matching "acid" in "fatty acids" as ascorbic acid). All numbers above reflect the corrected **manual assessment** — each of the 52 query–result pairs was read in full and judged against the source PDF content. See `results/manual_helpfulness_assessment.md` for the per-query breakdown.

## Repository Structure

```
├── RAG_Challenge_Comparison_Report.md   # Full technical comparison report
├── blog_post.md                         # Public-facing blog post
├── scripts/
│   ├── bench_winner.py                  # 16-query benchmark (winner)
│   ├── crosscheck_winner.py             # Fragment verification vs PDFs (winner)
│   ├── bench_scale_winner.py            # Scalability cosine benchmark (winner)
│   ├── scale_crosscheck_winner.py       # Scalability answer-helpfulness (winner)
│   ├── query_noobmaster.py              # 16-query benchmark (noobmaster baseline)
│   ├── verify_pdf_data.py               # Ground-truth extraction from source PDFs
│   ├── audit_full.py                    # Full 4-phase audit (both solutions, both benchmarks)
│   ├── corrected_audit.py               # Re-audit with exact original query texts
│   ├── read_pdf.py                      # PDF reader for winner's data
│   ├── copy_scale_pdfs.py               # Scalability test setup
│   ├── peek_scalability.py              # Scalability PDF preview
│   ├── search_repos.py                  # GitHub repo discovery
│   └── filter_blanche.py               # GitHub repo filtering
├── results/
│   ├── manual_helpfulness_assessment.md # Manual per-query assessment (ground truth)
│   ├── audit_full_results.txt           # Full audit output (both solutions)
│   ├── winner_results.txt               # Winner 16-query scores + fragments
│   ├── winner_crosscheck.txt            # Winner fragment verification verdicts
│   ├── winner_scale_results.txt         # Winner scalability scores
│   ├── winner_scale_crosscheck.txt      # Winner scalability verification
│   ├── noobmaster_results.txt           # Noobmaster baseline scores
│   ├── noob_scale_results.txt           # Noobmaster scalability scores
│   ├── pdf_verification.txt             # Ground-truth key values from source PDFs
│   ├── search_results.txt               # GitHub search output
│   └── blanche_results.txt              # GitHub filter output
└── scalability_data/                    # 6 unseen PDFs used for scalability testing
```

## How to Reproduce the Benchmarks

All scripts are in `scripts/`. They use hardcoded paths that you will need to adjust to your own setup. The instructions below describe the logical order and prerequisites for each step.

### Prerequisites

1. **Python environment** with `sentence-transformers`, `numpy`, `pdfplumber`, `psycopg2` installed
2. **Noobmaster's solution** cloned from [github.com/mohamedyaakoubi/RBG-ARSII-RAG](https://github.com/mohamedyaakoubi/RBG-ARSII-RAG) with its PostgreSQL + pgvector Docker container running (`docker-compose up -d`)
3. **Winner's solution** cloned from [github.com/AyaZantour/RagProject](https://github.com/AyaZantour/RagProject) with its index built (run `python app.py` once to auto-build from enzyme PDFs)
4. **Enzyme PDFs** placed in both solutions' data directories
5. **Scalability PDFs** (6 unseen product PDFs) in a `scalability_data/` folder

### Step 1 — Ground Truth Extraction

```bash
python scripts/verify_pdf_data.py
```

Reads all source PDFs with pdfplumber and extracts key factual values (storage conditions, enzyme activity, allergens, shelf life, packaging, microbial source). Outputs `pdf_verification.txt` — the reference against which all fragment assessments are checked.

### Step 2 — 16-Query Benchmark

```bash
# Noobmaster (requires PostgreSQL container running)
python scripts/query_noobmaster.py

# Winner
python scripts/bench_winner.py
```

Each runs the same 16 queries against its respective solution and saves the top-3 results with cosine scores and full fragment text. Outputs: `noobmaster_results.txt`, `winner_results.txt`.

### Step 3 — Fragment Cross-Check (Automated)

```bash
python scripts/crosscheck_winner.py
```

For each of the winner's 16 retrieved fragments, reads the claimed source PDF and checks whether the fragment's content matches the expected product/data. Outputs: `winner_crosscheck.txt` with per-query GOOD/PARTIAL/MISS verdicts.

> **Important:** This is the automated keyword-based check. It has known false positives (e.g., "acid" in "fatty acids" counted as ascorbic acid). The manual assessment in `results/manual_helpfulness_assessment.md` supersedes these automated verdicts.

### Step 4 — Scalability Benchmark

```bash
# Winner scalability (copies unseen PDFs, rebuilds index, queries, restores original)
python scripts/bench_scale_winner.py

# Winner scalability cross-check
python scripts/scale_crosscheck_winner.py
```

These scripts temporarily add 6 unseen product PDFs to the winner's data, rebuild the index (176 → 239 vectors), run 10 scalability queries, then restore the original index. Noobmaster scalability results are produced by the full audit (Step 5) since scalability embeddings are already in the PostgreSQL database.

### Step 5 — Full Audit (Both Solutions, Both Benchmarks)

```bash
python scripts/audit_full.py
```

Comprehensive 4-phase audit:
- **Phase 1A:** Noobmaster 16-query benchmark (temporarily removes scalability embeddings from PostgreSQL, runs queries, restores them)
- **Phase 1B:** Winner 16-query benchmark (already clean at 176 vectors)
- **Phase 2A:** Noobmaster scalability (all 1762 embeddings including scalability data)
- **Phase 2B:** Winner scalability (copies PDFs, rebuilds to 239 vectors, queries, restores to 176)

Outputs: `audit_full_results.txt`.

### Step 6 — Corrected Audit (Original Query Texts)

```bash
python scripts/corrected_audit.py
```

The full audit (Step 5) used slightly reworded queries for some scalability questions. This re-runs scalability with the **exact original query texts** and also verifies that the COMP query score matches exactly (0.5210 with competition-PDF text vs 0.5251 with normalized text). Output: stdout only.

### Step 7 — Manual Assessment (No Script)

The final and authoritative helpfulness assessment was done manually — no script, no keywords. Each of the 52 R1 fragments was read against the question asked and the source PDF content. Verdicts are documented in `results/manual_helpfulness_assessment.md`. This is the ground truth that the report and blog post numbers are based on.

## Methodology

All benchmarks use the same 16-query set derived from the competition's enzyme PDF corpus. Each query targets a specific factual value (dosage, temperature, pH, storage condition) that must be retrievable from the source documents.

- **Retrieval benchmark**: cosine similarity of top-1 result using `all-MiniLM-L6-v2` (384-dim), the model mandated by the competition
- **Automated answer helpfulness**: keyword-based cross-check of returned fragments against source PDFs via pdfplumber — fast but produces false positives
- **Manual answer helpfulness**: each R1 fragment read in full and judged on (1) correct product? (2) answers the question? (3) actionable? — this is the authoritative assessment
- **Scalability**: 10 additional queries on 6 unseen PDFs not in the original corpus, testing retrieval generalization

## Competition Context

- **Organizer**: ARSII (Association of Tunisian Students in Computer Science) in partnership with Rose Blanche Group
- **Mandatory requirement**: PostgreSQL database with pgvector extension, table schema `embeddings(id, id_document, texte_fragment, vecteur VECTOR(384))`
- **Winner's non-compliance**: Used NumPy `.npz` file + JSON instead of PostgreSQL — a departure from the stated constraint

## Related Repositories

- **Noobmaster's solution**: [github.com/mohamedyaakoubi/RBG-ARSII-RAG](https://github.com/mohamedyaakoubi/RBG-ARSII-RAG)
- **Winner's solution**: [github.com/AyaZantour/RagProject](https://github.com/AyaZantour/RagProject)
- **Benchmarking & reporting tools** (this repo): [github.com/mohamedyaakoubi/noobmaster-vs-double_a--winner--](https://github.com/mohamedyaakoubi/noobmaster-vs-double_a--winner--)

This repository contains only the benchmarking scripts, results, and reports. The original solution repositories remain untouched — no benchmark code was added to either.
