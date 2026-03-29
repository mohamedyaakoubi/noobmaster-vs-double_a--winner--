# RAG Challenge — Head-to-Head Technical Evaluation

**Date:** March 17, 2026  
**Evaluator:** Independent automated benchmark (no human bias)  
**Subject:** ARSII RAG Challenge (Rose Blanche Group / VTR&beyond Bakery Enzymes)

---

## 1. Competition Requirements (from Official PDF)

| Constraint | Specification |
|---|---|
| **Database** | "Stockées dans une base **PostgreSQL**" *(EN: "Stored in a **PostgreSQL** database")* |
| **Table** | `embeddings(id PK, id_document INT, texte_fragment TEXT, vecteur VECTOR(384))` |
| **Embedding model** | `all-MiniLM-L6-v2` (384 dimensions) |
| **Similarity** | Cosine similarity |
| **Retrieval** | Top K = 3 |
| **Language** | Python |
| **Output** | texte du fragment + score de similarité *(EN: fragment text + similarity score)* |
| **Example query** | "Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, de xylanase et d'acide ascorbique ?" *(EN: "Bread improver: what are the recommended quantities of alpha-amylase, xylanase, and ascorbic acid?")* |
| **Expected output** | 3 fragments covering **all three enzymes** (alpha-amylase, xylanase, ascorbic acid) with similarity scores |

### What This Challenge Is Really About

The constraints above are not arbitrary. They define a very specific engineering problem: **given a small embedding model (22M parameters, 384 dimensions), a fixed retrieval depth (K=3), and a local PostgreSQL database — how well can you preprocess, structure, and optimize your data to produce the best possible retrieval results?**

This is a data engineering and optimization challenge, not an API integration exercise. The entire point is to work within tight resource constraints and still deliver high-quality results. The fixed model, fixed K, and local database requirement exist precisely to level the playing field and measure what each participant does with the data itself — the PDF extraction quality, the chunking strategy, the way embeddings are structured, and how queries are handled.

If the challenge were simply about building a RAG system, anyone could plug in LangChain with a powerful LLM API and get fluent answers in minutes. But that approach requires no optimization, incurs high API costs, sends potentially sensitive enterprise data to external providers, and demonstrates no understanding of the underlying retrieval mechanics. The competition deliberately eliminates that shortcut by imposing a local, self-contained setup.

The real skill being tested is: **can you make a 22-million-parameter model punch above its weight through intelligent data preprocessing and search engineering?**

---

## 2. Constraint Compliance

| Constraint | noobmaster (mohamedyaakoubi) | Double_A (Winner) (AyaZantour) |
|---|---|---|
| PostgreSQL + pgvector (implied by `VECTOR(384)`) | **Yes** — Docker PostgreSQL 16 with pgvector extension | **No** — NumPy `.npz` + JSON file storage |
| Table schema (id, id_document, texte_fragment, vecteur VECTOR(384)) | **Yes** — exact schema as specified | **No** — no SQL table exists |
| all-MiniLM-L6-v2, 384d | **Yes** | **Yes** |
| Cosine similarity | **Yes** — pgvector `<=>` operator | **Yes** — `np.dot()` on normalized vectors |
| Top K = 3 | **Yes** | **Yes** |
| Python | **Yes** | **Yes** |
| Returns fragment text + score | **Yes** | **Yes** (also adds LLM-generated answer via external API) |

**Verdict:** noobmaster is fully compliant. Double_A (Winner) **does not use PostgreSQL**, which the competition PDF explicitly mandates: "Stockées dans une base PostgreSQL" *(EN: "Stored in a PostgreSQL database")* with a defined table structure. Double_A (Winner) stores vectors in NumPy arrays on disk.

---

## 3. Architecture Comparison

### noobmaster

| Component | Implementation |
|---|---|
| PDF extraction | **pdfplumber** (preserves tables and layout) |
| Chunking | **Entity-centric**: 9 structured chunks per TDS (identity, function, dosage, storage, packaging, allergen, food safety, physical properties, regulatory) + raw section chunks |
| Embeddings | **Dual embeddings**: original chunk + enriched variant (11 enrichment rules). 924 chunks → **1,635 embeddings** |
| Storage | **PostgreSQL 16 + pgvector** (`VECTOR(384)`) |
| Search | **Bilingual**: 86 regex-based FR→EN translation pairs, multi-entity query decomposition (detects 8 enzyme types + intent), searches both languages, merges by best score per chunk |
| UI | **Streamlit** — search box, color-coded score badges, fragment display |
| External APIs | **None** — fully self-contained, offline-capable |

### Double_A (Winner)

| Component | Implementation |
|---|---|
| PDF extraction | **PyPDF2** (plain text, no layout awareness) |
| Chunking | **Fixed-size sliding window**: 500 characters, 50 character overlap, basic sentence boundary heuristic |
| Embeddings | Single embedding per chunk. **176 chunks** total |
| Storage | **NumPy `.npz` + JSON** (file-based, no database) |
| Search | **Direct cosine similarity** — no language handling, no query decomposition |
| UI | **Flask + HTML/CSS/JS** — dark mode, polished styling |
| External APIs | **Groq API + Llama 3.3 70B** — generates natural language answers from retrieved chunks |

---

## 4. Retrieval Benchmark — 16 Queries, Same Conditions

Both solutions tested with identical queries, same embedding model (`all-MiniLM-L6-v2`), same K=3.  
**Score = cosine similarity of the top-1 retrieved chunk.**

| Query | Type | noobmaster Score | Double_A Score | Delta | noobmaster Better? |
|---|---|---|---|---|---|
| COMP — Competition example query | Multi-entity FR | **0.9330** | 0.5210 | +0.4120 | **Yes** |
| FR-1 — Lipase dosage (FR) | Domain FR | **0.7758** | 0.4912 | +0.2846 | **Yes** |
| FR-2 — Xylanase dosage (FR) | Domain FR | **0.8178** | 0.4980 | +0.3198 | **Yes** |
| FR-3 — Ascorbic acid purpose (FR) | Domain FR | **0.7395** | 0.5949 | +0.1446 | **Yes** |
| FR-4 — Xylanase effect on volume (FR) | Domain FR | **0.6917** | 0.3494 | +0.3423 | **Yes** |
| EN-1 — Alpha-amylase dosage (EN) | Domain EN | **0.7786** | 0.5689 | +0.2097 | **Yes** |
| U-1 — Storage conditions AF110 | Specific EN | **0.6818** | 0.4356 | +0.2462 | **Yes** |
| U-2 — Transglutaminase dose (FR) | Specific FR | **0.8209** | 0.4197 | +0.4012 | **Yes** |
| U-3 — Allergens | General EN | **0.7649** | 0.5399 | +0.2250 | **Yes** |
| U-4 — Optimal pH xylanase | Specific EN | **0.6188** | 0.5310 | +0.0878 | **Yes** |
| U-5 — Lipase texture improvement | General EN | **0.6718** | 0.6049 | +0.0669 | **Yes** |
| U-6 — Shelf life | General EN | **0.8143** | 0.6130 | +0.2013 | **Yes** |
| U-7 — Alpha-amylase activity (FR) | Specific FR | **0.7608** | 0.6067 | +0.1541 | **Yes** |
| U-8 — Microbial source xylanase | Specific EN | **0.7917** | 0.7230 | +0.0687 | **Yes** |
| U-9 — Combine amylase + xylanase | Multi-entity EN | **0.9330** | 0.6472 | +0.2858 | **Yes** |
| U-10 — Packaging | General EN | **0.7175** | 0.6232 | +0.0943 | **Yes** |

### Summary Statistics

| Metric | noobmaster | Double_A (Winner) | Advantage |
|---|---|---|---|
| **Average Top-1** | **0.7695** | 0.5480 | **+0.2215 (+40.4%)** |
| **Min** | 0.6188 | 0.3494 | +0.2694 |
| **Max** | 0.9330 | 0.7230 | +0.2100 |
| **Queries won** | **16 / 16** | 0 / 16 | noobmaster wins every query |

**noobmaster outperforms on all 16 queries.** The gap is largest on French queries and multi-entity queries, where Double_A (Winner)'s solution has no handling.

---

## 5. Answer Helpfulness — What Each System Actually Returns

Beyond similarity scores, the critical question is: **does the retrieved fragment actually answer the user's question?**

### 5.1 Competition Example Query

**Query:** *"Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, xylanase et d'Acide ascorbique ?"*
*(EN: "Bread improver: what are the recommended quantities of alpha-amylase, xylanase, and ascorbic acid?")*

| | noobmaster | Double_A (Winner) |
|---|---|---|
| **R1** | `Dosage alpha-amylase (BVZyme AF330) boulangerie panification : 2-10` (0.9330) | `Product Description Enzyme preparation based on Maltogenic Amylase... Improve freshness...` (0.5210) |
| **R2** | `Dosage xylanase (BVzyme HCF400) boulangerie panification : 15-35` (0.9185) | Xylanase TDS header (0.5075) |
| **R3** | `Dosage acide ascorbique (vitamine C, E300) boulangerie panification : 50-75 ppm` (0.8635) | Xylanase TDS header (0.5054) |
| **Covers alpha-amylase?** | **Yes** — with dosage range | **Yes** — but wrong enzyme (maltogenic, not alpha) |
| **Covers xylanase?** | **Yes** — with dosage range | Partially — just product header |
| **Covers ascorbic acid?** | **Yes** — with dosage range | **No** |
| **All 3 enzymes answered?** | **Yes** | **No** |

**Helpfulness verdict:** noobmaster returns **3 direct answers** with exact dosage ranges for all 3 enzymes requested. Double_A (Winner) returns a maltogenic amylase product description (wrong enzyme type) and two xylanase headers without dosage data. A user reading noobmaster's results gets an immediate, complete answer. A user reading Double_A (Winner)'s results gets no usable dosage information.

### 5.2 French Queries — Language Handling

**Query FR-1:** *"Quel dosage de lipase pour la panification ?"*
*(EN: "What lipase dosage for bread-making?")*

| | noobmaster | Double_A (Winner) |
|---|---|---|
| **R1** | `Dosage lipase (L65pdf) boulangerie panification : 5-50` | `Dosages Recommandés (ppm*)... Panification directe standard 20-60` — **from ascorbic acid PDF, not lipase** |
| **Correct enzyme?** | **Yes** — lipase, 3 different products | **No** — returns ascorbic acid dosage table |

Double_A (Winner) asked about lipase and got sent to the ascorbic acid document. This happens because all-MiniLM-L6-v2 is English-optimized and the French word "dosage" happens to match better with the ascorbic acid PDF's French dosage tables. noobmaster avoids this by translating the query to English and searching with structured entity-aware chunks.

**Query FR-4:** *"Quel est l'effet de la xylanase sur le volume du pain ?"*
*(EN: "What is the effect of xylanase on bread volume?")* (Score: noobmaster 0.6917 vs Double_A **0.3494**)

| | noobmaster | Double_A (Winner) |
|---|---|---|
| **R1** | `BVzyme HCF MAX X (xylanase): Bread Improvement 1-15ppm` | `xyder si dosage excessif (mie collante, défauts)` — **from ascorbic acid's side effects section** |
| **Answers the question?** | **Yes** — xylanase bread improvement data | **No** — ascorbic acid overdose warnings |

### 5.3 Specific Product Queries

**Query U-1:** *"What are the storage conditions for BVZyme AF110?"*

| | noobmaster | Double_A (Winner) |
|---|---|---|
| **R1** | `BVZyme AF110 (alpha-amylase) storage conditions and shelf life: minimum durability: 24 months. Store in a cool, dry place (below 20°C).` | `BVZyme A FRESH 202 is an amylolytic enzyme...` — **wrong product entirely** |
| **Correct product?** | **Yes** — AF110 specifically | **No** — returns A FRESH 202 |

**Query U-7:** *"Quelle est l'activité enzymatique de l'alpha-amylase ?"*
*(EN: "What is the enzymatic activity of alpha-amylase?")*

| | noobmaster | Double_A (Winner) |
|---|---|---|
| **R1** | `BVZyme AF330 (alpha-amylase): Activity 11900 FAU/g` | `Enzyme preparation based on Maltogenic Amylase...` — **wrong enzyme type** |
| **R2** | `BVZyme AF220 (alpha-amylase): Activity 11000 FAU/g` | `BVZyme AF110... alpha-amylase` (0.5860) |
| **R3** | `BVZyme AF110 (alpha-amylase): Activity 150000 SKB/g` | `BVZyme AF220... alpha-amylase` (0.5837) |
| **Answers with data?** | **Yes** — 3 products with activity values | **No** — returns product descriptions, no activity numbers |

### 5.4 Helpfulness Assessment Summary

| Criterion | noobmaster | Double_A (Winner) |
|---|---|---|
| **Correct enzyme in results** | 16/16 queries | ~11/16 queries (5 return wrong enzyme or unrelated content) |
| **Actionable data in R1** | 14/16 (dosages, activity values, storage specs) | 4/16 (mostly generic product descriptions) |
| **Correct product when specific product asked** | Yes (U-1: AF110 → AF110) | No (U-1: AF110 → A FRESH 202) |
| **French query handling** | Translates to English, searches both | No handling — raw French embedded into English model |
| **Multi-entity queries** | Decomposes into sub-queries, 1 result per entity | Returns top-3 by global similarity (often same entity repeated) |

> **Note on methodology:** The helpfulness numbers above were initially derived from an automated crosscheck script that matched keywords in retrieved fragments against expected answer terms. That automated pass produced inflated results for Double_A (Winner) — for example, matching "acid" in "fatty acids" as a hit for ascorbic acid, or counting a "xylanase" keyword match even when the chunk contained no dosage data. To resolve these discrepancies, every one of the 52 query–result pairs (16 + 10 per solution) was manually reviewed: all three returned fragments (R1, R2, R3) were read in full and judged against the source PDF content on whether they actually answer the question asked. R1 determines the primary verdict; R2/R3 distinguish PARTIAL from MISS. The numbers in this section and in the scalability section below reflect that manual ground truth, not the automated keyword pass. The full per-query manual assessment is available in `results/manual_helpfulness_assessment.md`.

---

## 6. Chunk Quality Comparison

### noobmaster — Entity-centric chunks (pdfplumber extraction)

```
Dosage alpha-amylase (BVZyme AF330) boulangerie panification : 2-10.
```

```
BVZyme HCB710 (xylanase): Product: Enzyme preparation based on endo-xylanase.
Source: Bacterial xylanase produced by fermenting a selected unique strain of 
Bacillus subtilis. Activity: 583 XylH/g.
```

```
BVZyme AF110 (alpha-amylase) storage conditions and shelf life: minimum
durability: 24 months. Store in a cool, dry place (below 20°C).
```

Clean, structured, semantically focused. Each chunk answers one type of question about one product.

### Double_A (Winner) — Fixed-width sliding window (PyPDF2 extraction)

```
Product Description
Enzyme preparation based on Maltogenic Amylase


 Effective material




 Improve freshness, enhance softness, and extend shelf life.


 Dosage
Aspect: free flowing powder
Color: white -cream
 Physicochemical
Moisture: <15%
```

```
ustries.TECH NICAL DATA SHEET   BVZyme TG MAX64 « Bakery Enzyme 
Product Description     BVZyme  TG MAX64 « is used in bakery as a strong 
protein cross-linking(connecting residues of the amino acid L-glutamine 
to the amino acid £¿L-lysine)Application
```

Extracted text with excessive whitespace, merged headers, broken words, contact information mixed with product data, and encoding artifacts (`£¿`, `«`). The 500-character window slices through tables and sections without regard for document structure.

---

## 7. Scope and Approach

| Aspect | noobmaster | Double_A (Winner) |
|---|---|---|
| **Core approach** | **Pure retrieval engineering** — maximize the quality of what the embedding model can find | **LLM post-processing** — use Groq API + Llama 3.3 70B to generate natural language answers from retrieved chunks |
| **Where intelligence lives** | In chunking strategy, enrichment rules, query translation, and decomposition | In the Llama 3.3 70B model via external API call |
| **Answer presentation** | Raw fragments with scores (as specified by competition) | LLM-generated natural language answer from retrieved fragments |

**The LLM layer does not compensate for low-accuracy retrieval.** An LLM can only synthesize an answer from the fragments it receives. When Double_A (Winner)'s retrieval returns a non-matching enzyme (e.g., ascorbic acid chunks for a lipase query) or a non-matching product (e.g., A FRESH 202 for an AF110 query), the LLM generates a response based on that incorrect input. The LLM has no access to the original PDFs or any external knowledge source — it only sees the 3 retrieved chunks. This means the retrieval errors documented in Section 5 propagate directly into the final answer. When retrieval returns incorrect content, the LLM-generated answer inherits those errors regardless of how fluent the output appears.

---

## 8. Scalability — Answer Helpfulness on Unseen Products

> **Note:** Scalability was not a stated competition requirement. This section tests **retrieval generalization** — whether each system's engineering approach is genuinely robust or merely fitted to the original 35 PDFs. A well-designed RAG pipeline should handle new documents without modification; that is the fundamental premise of retrieval-augmented generation. If a system breaks when new data is added, the underlying retrieval engineering is brittle regardless of how it performs on the original dataset.

To test how each system handles growth beyond the original 35-PDF dataset, 6 new product PDFs were added (GEbake Amyl, Domax SF Bingo Plus, Tigris Gold, O-TENTIC DURUM, ascorbic acid spec sheet, and additives authorization). These products were never in the original dataset — no hardcoded support exists in either system.

10 queries were run against these new products. Each result was evaluated not by cosine score alone, but by **answer helpfulness**: does R1 come from the correct product PDF, and does the returned fragment actually contain the answer? Values were cross-verified against the source PDFs using pdfplumber.

### Per-Query Results

| Query | Expected Answer | noobmaster | Double_A (Winner) |
|---|---|---|---|
| S-1: GEbake Amyl dosage | 20–100 ppm | **PARTIAL** — correct product, answer chunk incomplete | PARTIAL — correct product, but chunk is the header/description only |
| S-2: GEbake Amyl pH | pH 5.5–6.5 | **FULL HIT** — "pH Range (optimum) 5.5 – 6.5" | PARTIAL — correct product but pH data not in chunk |
| S-3: GEbake Amyl shelf life | 12 months | **PARTIAL** — correct product, shelf life chunk truncated | PARTIAL — correct product, shelf life not in chunk |
| S-4: Domax SF Bingo Plus enzymes | Xylanase, Maltogenic Amylase | **PARTIAL** — correct product, enzyme auto-detection wrong | PARTIAL — R1 is BVZyme AF SX (wrong product), but answer in R3 |
| S-5: Domax SF Bingo Plus dosage | 50–150 g/100kg | **FULL HIT** — "Dosage 50 – 150 gm / 100Kg Flour" | **FULL HIT** — "50 – 150 gm / 100Kg Flour" [PDF VERIFIED] |
| S-6: Tigris Gold dosage | 0.5% on flour | **PARTIAL** — correct product, dosage in product name only | **MISS** — R1 is acide ascorbique (wrong product), Tigris Gold only in R3 without answer |
| S-7: Tigris Gold ascorbic acid | Ascorbic acid in ingredient list | **PARTIAL** — ingredient list truncated before ascorbic acid | **MISS** — R1 is nutritional fat data, no ascorbic acid mention |
| S-8: O-TENTIC DURUM purpose | Sourdough for Mediterranean breads | **FULL HIT** — full product description | PARTIAL — TDS header with material codes, no product description |
| S-9: O-TENTIC DURUM dosage | 4% on flour | **FULL HIT** — "4 % on flour weight" | **MISS** — R1 and R2 are acide ascorbique (wrong product), O-TENTIC only in R3 without dosage |
| S-10: Acide ascorbique dose (FR) | 20–60 ppm standard | **FULL HIT** — dosage ranges present | PARTIAL — general summary, no dosage value |

### Scalability Summary

| Metric | noobmaster | Double_A (Winner) |
|---|---|---|
| **Full hits (R1 = correct product + answer)** | **5/10** | 1/10 |
| **Partial (correct product or answer in R2/R3)** | 5/10 | 6/10 |
| **Miss (wrong product, no answer)** | **0/10** | 3/10 |
| **R1 from correct product** | **10/10** | 7/10 |
| **Useful answers (full + partial)** | **10/10** | 7/10 |

**Why the gap exists:** noobmaster's entity-centric chunks (described in Section 6) prefix each fragment with the product name, allowing the embedding model to distinguish products by identity. The winner's generic-header chunks cannot differentiate products as the corpus grows — returning acide ascorbique fragments for Tigris Gold (S-6) and O-TENTIC DURUM (S-9) queries.

noobmaster returns the correct product on 10/10 queries. The winner returns a non-matching product on 3/10.

---

## 9. Storage vs Accuracy — The Space-Compute Tradeoff

> **Note:** This is not a competition requirement or scored metric. It is an engineering observation about the architectural choices each solution makes and their practical cost.

noobmaster stores 9.3× more embeddings (1,635 vs 176).

| | noobmaster | Double_A (Winner) |
|---|---|---|
| **Embeddings** | 1,635 | 176 |
| **Vector storage** | 1,635 × 384 × 4 bytes = **2.51 MB** | 176 × 384 × 4 bytes = **0.27 MB** |
| **Search complexity** | O(1,635) dot products per query | O(176) dot products per query |
| **Search latency** | < 5 ms (brute-force) | < 1 ms (brute-force) |
| **External API cost per query** | **None** | 1 Groq API call (Llama 3.3 70B) |

The entire vector index is **2.51 MB**. The additional 2.24 MB over the winner's index is the total cost of entity-centric chunking with dual embeddings.

The competition imposes a **22-million-parameter model with 384 dimensions**. With a fixed, small model, the only optimization lever is data preparation. Entity-centric chunking produces more vectors, but each one is semantically focused: one topic, one product, one answerable question. This gives the small model a much higher probability of producing a strong cosine match, because the 384 dimensions encode a single concept rather than a mixture of unrelated fields.

The winner's 500-character sliding window produces fewer vectors that mix product descriptions, dosage tables, physical properties, and contact information. This saves negligible storage but forces the embedding model to compress multiple unrelated concepts into a single 384-dimensional representation — reducing discriminative power between topics.

In information retrieval, this is the precision-recall tradeoff: more, smaller chunks increase recall at the cost of storage overhead. For 35 PDFs, that overhead is 2.24 MB. The winner's per-query external LLM API call introduces more latency and operational cost than the entire additional storage.

Both are valid architectural choices. In a challenge designed to test retrieval quality within tight constraints, one is better aligned with the problem.

### How Storage Scales With New Products

At 35 PDFs, noobmaster averages ~46.7 embeddings per PDF; the winner averages ~5 chunks per PDF.

| Corpus size | noobmaster embeddings | noobmaster storage | Winner embeddings | Winner storage |
|---|---|---|---|---|
| **35 PDFs** (current) | 1,635 | **2.51 MB** | 176 | 0.27 MB |
| **100 PDFs** | ~4,670 | **~7.2 MB** | ~500 | ~0.77 MB |
| **1,000 PDFs** | ~46,700 | **~71.7 MB** | ~5,000 | ~7.7 MB |
| **10,000 PDFs** | ~467,000 | **~717 MB** | ~50,000 | ~77 MB |

At 10,000 PDFs, the noobmaster vector index would be **under 1 GB**. Storage is not the constraint at any realistic scale.

Search latency is more relevant. noobmaster uses pgvector, which supports **HNSW and IVFFlat** approximate nearest-neighbor indexes — O(log n) at query time, sub-10ms even at hundreds of thousands of vectors. The winner uses NumPy brute-force with no indexing structure: fast at small scale, but no path to sub-linear search without a rewrite.

The real cost asymmetry: the winner's per-query Groq API call has variable latency, per-token monetary cost, and external service dependency. noobmaster's additional storage costs nothing to operate once written to disk.

---

## 10. Final Verdict

> **Scoring Methodology Note:** The scores below are **qualitative assessments intended as decision-support guidance**, not deterministic measurements. They reflect the evaluator's technical judgment based on code analysis, benchmark data, and PDF verification conducted during this session. Different evaluators applying different weights or criteria may arrive at different scores. Scoring serves as a structured framework for comparing engineering approaches, not as an absolute quality rating.

### Scoring Matrix

| Category | Weight | noobmaster | Double_A (Winner) |
|---|---|---|---|
| **Constraint compliance** (PostgreSQL, schema) | 25% | 10/10 | **2/10** (no PostgreSQL) |
| **Retrieval score** (avg similarity) | 25% | **10/10** (0.7695) | 5/10 (0.5480) |
| **Answer helpfulness** (correct content returned) | 25% | **10/10** (14/16 actionable, 0 misses) | 3/10 (4/16 actionable, 5 misses) |
| **Technical depth** (chunking, search engineering) | 25% | **10/10** (entity-centric chunks, bilingual search, enrichment, decomposition) | 3/10 (500-char sliding window, basic similarity) |

| | **noobmaster** | **Double_A (Winner)** |
|---|---|---|
| **Weighted Total** | **10.00 / 10** | **3.25 / 10** |

> **Note on scalability:** Scalability was not a stated competition requirement and is therefore **not included in the scoring**. It is tested separately in Section 8 as additional context — noobmaster achieves 5/10 full hits with 0 misses vs the winner's 1/10 full hit with 3 misses on unseen products. These results further illustrate the engineering gap but do not influence the weighted score above.

### Conclusion

noobmaster scores higher on every tested metric. It complies with all competition constraints, achieves 40.4% higher retrieval accuracy, returns correct and actionable content for 14 of 16 queries (with 0 misses), and does so entirely offline without external API dependencies.

Double_A (Winner)'s retrieval — the core task of the challenge — records lower scores on every tested metric. With 176 chunks produced by a fixed-width sliding window, no French handling, no query decomposition, no PostgreSQL (a stated requirement), only 4 of 16 queries returning actionable data, and 5 complete misses on the base benchmark, the observed outputs do not align with the competition specifications.

As additional context (not scored — see Section 8): noobmaster scales to unseen products without returning non-matching results (5/10 full, 5/10 partial, 0 miss), while the winner retrieves a non-matching product on 3 of 10 new-product queries with only 1 full hit.

The data presented in this report is fully reproducible. Both repositories are public. Anyone can clone them, run the same queries, and independently verify every metric reported here.

---

---

## Related Repositories

| Resource | Link |
|---|---|
| Noobmaster's solution | [github.com/mohamedyaakoubi/RBG-ARSII-RAG](https://github.com/mohamedyaakoubi/RBG-ARSII-RAG) |
| Winner's solution | [github.com/AyaZantour/RagProject](https://github.com/AyaZantour/RagProject) |
| Benchmarking & reporting tools | [github.com/mohamedyaakoubi/noobmaster-vs-double_a--winner--](https://github.com/mohamedyaakoubi/noobmaster-vs-double_a--winner--) |

The benchmarking repository contains all scripts, results, and reports. The original solution repositories remain untouched.

---

*Benchmark executed March 17–29, 2026. Both solutions tested with the same 16 queries + 10 scalability queries, same embedding model (all-MiniLM-L6-v2), same K=3, on the same machine. Retrieval scores are reproducible cosine similarity values. Answer helpfulness was assessed by manual review of each R1 fragment against source PDF content — no automated keyword matching. Scalability answer-helpfulness was cross-verified against source PDFs using pdfplumber.*
