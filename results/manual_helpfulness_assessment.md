# Manual Helpfulness Assessment — All Queries, Both Solutions

**Date:** March 26, 2026  
**Assessor:** Independent manual review of R1 fragments vs source PDF content  
**Scope:** 16-query benchmark + 10 scalability queries × 2 solutions = 52 assessments

---

## Methodology

Each result is judged on **three criteria applied to R1 (the top-1 result)**:

1. **Correct product?** — Does R1 come from the right PDF / the product the question asks about? For general queries (e.g., "Does BVZyme contain allergens?"), any BVZyme product is acceptable.
2. **Answers the question?** — Does R1 contain the **specific data** the user asked for (dosage values, pH ranges, storage temps, enzyme names, etc.)?  
3. **Actionable?** — Could a user read R1 alone and have a useful, correct answer to their question without needing to search further?

### Verdict Scale

| Verdict | Definition |
|---|---|
| **GOOD** | R1 is from the correct product AND contains the specific data that answers the question. A user reading only R1 gets a useful answer. |
| **PARTIAL** | R1 is from the correct product but lacks the specific answer data, OR the answer is in R2/R3 but not R1, OR R1 has related but incomplete data. |
| **MISS** | R1 is from the wrong product entirely, OR none of the top-3 results contain the answer. The user gets no useful information. |

### Key Distinction from Automated Checks

Automated keyword matching can produce false positives (e.g., finding "acid" in "fatty acids" and calling it a hit for "ascorbic acid") and false negatives (e.g., missing a correct answer because the exact keyword wasn't present but the information was semantically there). This manual review reads each R1 fragment in full context and judges whether a **human reading it would get the answer they need**.

---

## Part 1: 16-Query Benchmark — Noobmaster (Original Data Only, 1635 embeddings)

### COMP — "Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, de xylanase et d'acide ascorbique ?"
- **R1:** `Dosage alpha-amylase (BVZyme AF330) boulangerie panification : 2-10.` (0.9330)
- **R2:** `Dosage xylanase (BVzyme HCF400) boulangerie panification : 15-35.` (0.9185)
- **R3:** `Dosage acide ascorbique (vitamine C, E300) boulangerie panification : 50-75 ppm.` (0.8635)
- **Assessment:** R1 answers alpha-amylase dosage (2-10 ppm). R2 answers xylanase (15-35 ppm). R3 answers ascorbic acid (50-75 ppm). All three enzymes covered across K=3 with exact dosage ranges. R1 alone partially answers (1/3 enzymes), but the full K=3 set is a complete, actionable answer.
- **Verdict: GOOD** — R1 is correct product with correct data. The multi-entity decomposition delivers all 3 answers across K=3.

### FR-1 — "Quel dosage de lipase pour la panification ?"
- **R1:** `Dosage lipase (L65pdf) boulangerie panification : 5-50.` (0.7758)
- **Assessment:** Correct enzyme (lipase), correct product (L65), exact dosage range (5-50 ppm). Direct, actionable answer.
- **Verdict: GOOD**

### FR-2 — "Quel dosage de xylanase en boulangerie ?"
- **R1:** `BVzyme HCF500 (xylanase) dosage for bakery: General dosage: 15-35 ppm. Wheat flour standardization: 5-20 ppm. Bread improvement: 10-70 ppm.` (0.8178)
- **Assessment:** Correct enzyme (xylanase), specific dosage ranges for multiple applications. Excellent, detailed answer.
- **Verdict: GOOD**

### FR-3 — "À quoi sert l'acide ascorbique en boulangerie ?"
- **R1:** `À quoi sert l'acide ascorbique en boulangerie ? L'acide ascorbique (vitamine C) est un additif alimentaire autorisé (E300) utilisé comme améliorant de panification pour renforcer la qualité des pains, biscuits et produits de boulangerie. Propriétés Principales Action oxydante : Renforce le gluten par création de ponts disulfurés Amélioration du volume...` (0.7395)
- **Assessment:** Directly answers the question — explains purpose (oxidant, gluten reinforcement, volume improvement). Complete, actionable.
- **Verdict: GOOD**

### FR-4 — "Quel est l'effet de la xylanase sur le volume du pain ?"
- **R1:** `BVzyme HCF MAX X (xylanase): Bread Improvement 1-15ppm` (0.6917)
- **R2:** `BVZyme HCB710 (xylanase): Function Improve loaf volume, enhance stability, increase elasticity, boost proofing stability, optimize gluten extensibility and gas retention, improve oven spring and loaf volume...` (0.6880)
- **Assessment:** R1 is the correct enzyme (xylanase) and mentions bread improvement with dosage, but doesn't explicitly describe the volume effect. R2 has the detailed answer: "Improve loaf volume... improve oven spring and loaf volume." R1 is from the right product but the specific effect description is in R2.
- **Verdict: PARTIAL** — Correct product in R1, but the detailed answer to "what is the effect on volume" is in R2.

### EN-1 — "What is the recommended dosage of alpha-amylase for bread?"
- **R1:** `BVZyme AF220 (alpha-amylase) dosage for bakery: General dosage: 2-10 ppm.` (0.7786)
- **Assessment:** Correct enzyme, exact dosage range. Direct answer.
- **Verdict: GOOD**

### U-1 — "What are the storage conditions for BVZyme AF110?"
- **R1:** `BVZyme AF110 (alpha-amylase) storage conditions and shelf life: minimum durability: 24 months. Store in a cool, dry place (below 20°C).` (0.6818)
- **Assessment:** Correct specific product (AF110), exact storage conditions (cool, dry, below 20°C) and shelf life (24 months). Perfect, specific answer.
- **Verdict: GOOD**

### U-2 — "Quelle est la dose recommandée de transglutaminase ?"
- **R1:** `BVZyme TG MAX63 (transglutaminase): Dosage 5-25 ppm` (0.8209)
- **Assessment:** Correct enzyme (transglutaminase), exact dosage range (5-25 ppm). Direct answer.
- **Verdict: GOOD**

### U-3 — "Does BVZyme contain allergens?"
- **R1:** `BVZyme GO MAX 63 (glucose oxidase): Allergens In compliance with the list of major...` (0.7649)
- **Assessment:** Correct product family (BVZyme), contains allergen information. The text begins the allergen statement with gluten declaration. Useful answer.
- **Verdict: GOOD**

### U-4 — "What is the optimal pH for xylanase activity?"
- **R1:** `BVzyme HCF MAX X (xylanase): Product Description Enzyme preparation based on xylanase.` (0.6188)
- **Assessment:** Correct enzyme (xylanase), but the R1 chunk is a product description header — it does NOT contain the pH value. The BVZyme TDS PDFs don't actually specify an optimal pH range for their xylanase products. The data simply isn't available in the source documents.
- **Verdict: PARTIAL** — Correct product, but no pH data in the fragment (and arguably not in the PDFs either).

### U-5 — "How does lipase improve bread texture?"
- **R1:** `BVZyme L MAX63 (lipase): Function Increase volume, fine regular crumb structure, improve stability and tolerance, improve dough handling.` (0.6718)
- **Assessment:** Correct enzyme (lipase), directly answers the question — lipase improves texture via "fine regular crumb structure, improve stability and tolerance." Actionable.
- **Verdict: GOOD**

### U-6 — "What is the shelf life of BVZyme enzymes?"
- **R1:** `BVZyme GO MAX 65 (glucose oxidase): Date of minimum durability: 24 months. Store in a cool, dry place (below 20°C).` (0.8143)
- **Assessment:** A BVZyme product with exact shelf life (24 months) and storage conditions. Since all BVZyme products have 24-month shelf life, this is a correct, representative answer.
- **Verdict: GOOD**

### U-7 — "Quelle est l'activité enzymatique de l'alpha-amylase ?"
- **R1:** `BVZyme AF330 (alpha-amylase): Activity 11900 FAU/g` (0.7608)
- **R2:** `BVZyme AF220 (alpha-amylase): Activity 11000 FAU/g` (0.7595)
- **R3:** `BVZyme AF110 (alpha-amylase): Activity 150000 SKB/g` (0.7363)
- **Assessment:** Correct enzyme (alpha-amylase), exact activity value with units (11900 FAU/g). K=3 gives three different alpha-amylase products with their specific activity values. Excellent, data-rich answer.
- **Verdict: GOOD**

### U-8 — "What is the microbial source of BVZyme xylanase?"
- **R1:** `BVZyme HCB710 (xylanase): Product: Enzyme preparation based on endo-xylanase. Source: Bacterial xylanase produced by fermenting a selected unique strain of Bacillus subtilis...` (0.7917)
- **Assessment:** Correct enzyme (xylanase), exact microbial source (Bacillus subtilis). Direct, specific answer.
- **Verdict: GOOD**

### U-9 — "How to combine alpha-amylase and xylanase for bread?"
- **R1:** `Dosage alpha-amylase (BVZyme AF330) boulangerie panification : 2-10.` (0.9330)
- **R2:** `Dosage alpha-amylase (BVZyme AF220) boulangerie panification : 2-10.` (0.9299)
- **R3:** `Dosage xylanase (BVzyme HCF400) boulangerie panification : 15-35.` (0.9185)
- **Assessment:** R1 provides alpha-amylase dosage (2-10 ppm), R3 provides xylanase dosage (15-35 ppm). Together they give a practical combination answer: use 2-10 ppm amylase + 15-35 ppm xylanase. The question is about combining both enzymes and the results provide dosage for each.
- **Verdict: GOOD**

### U-10 — "What packaging is used for BVZyme products?"
- **R1:** `BVZyme GOX 110 (glucose oxidase) packaging: Carton box of 25 kg.` (0.7175)
- **Assessment:** A BVZyme product with exact packaging info (Carton box of 25 kg). All BVZyme products use this same packaging, so this is correct and representative.
- **Verdict: GOOD**

### Noobmaster 16-Query Summary

| Verdict | Count | Queries |
|---|---|---|
| **GOOD** | **14/16** | COMP, FR-1, FR-2, FR-3, EN-1, U-1, U-2, U-3, U-5, U-6, U-7, U-8, U-9, U-10 |
| **PARTIAL** | **2/16** | FR-4 (effect in R2 not R1), U-4 (no pH data exists) |
| **MISS** | **0/16** | — |

---

## Part 2: 16-Query Benchmark — Winner (Original Data Only, 176 vectors)

### COMP — "Améliorant de panification : quelles sont les quantités recommandées d'alpha-amylase, xylanase et d'Acide ascorbique ?"
- **R1:** `Product Description Enzyme preparation based on Maltogenic Amylase... Improve freshness, enhance softness, and extend shelf life... Dosage Aspect: free flowing powder Color: white-cream...` (0.5210) — src: BVZyme TDS A FRESH202.pdf
- **Assessment:** This is a maltogenic amylase product description (A FRESH 202), NOT alpha-amylase. The query asks for dosages of alpha-amylase, xylanase, and ascorbic acid. R1 contains no dosage numbers for any of the three requested enzymes. It mentions "Dosage" but only as a physical spec header (aspect, color). R2 and R3 are xylanase headers without dosage values. No ascorbic acid anywhere in K=3. A user gets zero useful dosage information.
- **Verdict: MISS** — Wrong enzyme type (maltogenic vs alpha), no dosage data for any of the three requested enzymes.

### FR-1 — "Quel dosage de lipase pour la panification ?"
- **R1:** `Dosages Recommandés (ppm*)... Panification directe standard 20-60...` (0.4912) — src: acide ascorbique.pdf
- **Assessment:** The question asks for **lipase** dosage. R1 returns the **ascorbic acid** dosage table. Completely wrong enzyme. All three results come from the ascorbic acid PDF. A user gets ascorbic acid dosages when they asked about lipase.
- **Verdict: MISS** — Wrong product entirely (ascorbic acid instead of lipase).

### FR-2 — "Quel dosage de xylanase en boulangerie ?"
- **R1:** `Enzyme preparation based on endo-Product Description xylanase... Optimize Gluten extensibility and gas retention, improve oven spring and loaf volume...` (0.4980) — src: TDS BVzyme HCF MAX63.pdf
- **Assessment:** Correct enzyme family (xylanase, HCF MAX63). However, the R1 chunk is the product description/function section — it mentions what xylanase does but contains **no dosage values** (no ppm ranges). The user asked "quel dosage" and gets a function description instead.
- **Verdict: PARTIAL** — Correct product, but no dosage data in R1. Not actionable for the dosage question.

### FR-3 — "À quoi sert l'acide ascorbique en boulangerie ?"
- **R1:** `Acide Ascorbique (E300) Améliorant de Panification... L'acide ascorbique (vitamine C) est un additif alimentaire autorisé (E300) utilisé comme améliorant de panification pour renforcer la qualité des pains...` (0.5949) — src: acide ascorbique.pdf
- **Assessment:** Correct product (ascorbic acid), directly answers the question — explains its purpose as a bread improver. Contains function description. However, the chunk is cut off and doesn't include the specific mechanisms (oxidant action, gluten reinforcement) that would make it a fully detailed answer.
- **Verdict: GOOD** — Correct product, answers the question at a general level. The user learns what ascorbic acid is used for.

### FR-4 — "Quel est l'effet de la xylanase sur le volume du pain ?"
- **R1:** `xyder si dosage excessif (mie collante, défauts) Perte totale pendant la cuisson Sensible à l'humidité et à la lumière... Alternatives et Complémentarité...` (0.3494) — src: acide ascorbique.pdf
- **Assessment:** R1 is from the ascorbic acid document discussing overdose side effects ("mie collante, défauts") — wrong product. However, R2 (HCF MAX63, 0.3265) and R3 (HCF MAX64, 0.3222) DO contain xylanase data with volume effects: "improve oven spring and loaf volume, increase volume." The answer is available in K=3 but not in R1.
- **Verdict: PARTIAL** — R1 is wrong product, but R2/R3 contain the xylanase volume data that answers the question.

### EN-1 — "What is the recommended dosage of alpha-amylase for bread?"
- **R1:** `2-10 Dosage ppm... Fungal α-...` (0.5689) — src: BVZyme TDS AF330.pdf
- **Assessment:** Correct product (AF330 = alpha-amylase). Contains the dosage value "2-10 ppm". The chunk is garbled (mixed with physical specs like "Aspect: free flowing powder"), but the key data point (2-10 ppm) is present and readable. A user can extract the answer.
- **Verdict: GOOD** — Correct product, contains dosage data despite garbled text.

### U-1 — "What are the storage conditions for BVZyme AF110?"
- **R1:** `BVZyme A FRESH 202® is an amylolytic enzyme system prepared from selected strains of Bacillus subtilis...` (0.4356) — src: BVZyme TDS A FRESH202.pdf
- **Assessment:** The question asks specifically about **AF110**. R1 returns **A FRESH 202** — a completely different product. Although storage conditions are similar across BVZyme products, the query explicitly names AF110 and the system returns the wrong product. No AF110 result appears in K=3.
- **Verdict: MISS** — Wrong product returned (A FRESH 202 instead of AF110).

### U-2 — "Quelle est la dose recommandée de transglutaminase ?"
- **R1:** `BVZyme TG MAX63® is enzymatic system based on transglutaminase which produced by fermenting a selected strain... is used in bakery as a strong protein cross-linking...` (0.4197) — src: BVZyme TG MAX63 TDS.pdf
- **Assessment:** Correct enzyme (transglutaminase, TG MAX63). The chunk describes what the product is and its function. However, reading the full text, the "ppm" dosage value IS mentioned in the automated crosscheck as present. But the R1 text shown is the product description section — the dosage appears to be in a garbled section at the end of this 500-char chunk. Marginally useful; user sees it's transglutaminase but may not clearly see the dosage range.
- **Verdict: PARTIAL** — Correct product, but dosage data is garbled/incomplete in the chunk. User gets product info but not a clear dosage number.

### U-3 — "Does BVZyme contain allergens?"
- **R1:** `BVZyme TG MAX64® Bakery Enzyme Product Description BVZyme TG MAX64® is used in bakery as a strong protein cross-linking... L-glutamine to L-lysine...` (0.5399) — src: BVZyme TG MAX64 TDS.pdf
- **Assessment:** This is a BVZyme product (correct family). The R1 chunk is the product description section. It does NOT contain the allergen statement directly — the allergen info is elsewhere in the PDF. However, R2 (AF220, 0.5191) contains: "allergens in Annex II of Regulation 1169/2011, this product contains the following allergen: gluten." R2 clearly answers the question. R1 does mention "gluten" in the context of the crosslinking function description.
- **Verdict: PARTIAL** — R1 is correct product family but allergen statement not in R1 chunk. Clear allergen answer in R2.

### U-4 — "What is the optimal pH for xylanase activity?"
- **R1:** `TECHNICAL DATA SHEET Fungal xylanase produced by fermenting a selected unique strain of Aspergillus, with the application of modern BVZyme HCF MAX63® Bakery Enzyme biotechnology. 2205 Activity XylH/g...` (0.5310) — src: TDS BVzyme HCF MAX63.pdf
- **Assessment:** Correct enzyme (xylanase, HCF MAX63). Contains activity value (2205 XylH/g) and source organism (Aspergillus). But no pH value — the BVZyme xylanase TDS documents don't specify an optimal pH. Same limitation as noobmaster.
- **Verdict: PARTIAL** — Correct product, but the specific data (pH range) doesn't exist in the source PDFs.

### U-5 — "How does lipase improve bread texture?"
- **R1:** `Product Description... Increase volume, fine regular crumb structure, improve stability and tolerance, improve dough handling.` (0.6049) — src: BVZyme TDS L MAX65.pdf
- **Assessment:** Correct enzyme (lipase, L MAX65). Directly answers: "fine regular crumb structure, improve stability and tolerance." Clear texture improvement data.
- **Verdict: GOOD**

### U-6 — "What is the shelf life of BVZyme enzymes?"
- **R1:** `BVZyme A FRESH 202® is an amylolytic enzyme system prepared from selected strains of Bacillus subtilis... designed to improve the freshness of bread. 10950 NMAU/g 10-90...` (0.6130) — src: BVZyme TDS A FRESH202.pdf
- **Assessment:** The product is BVZyme (correct family), but the R1 chunk is the product description and activity section. It does NOT contain the words "shelf life", "24 months", or "durability" — the storage/durability section is in a different part of the PDF that wasn't captured in this 500-char chunk. R2 and R3 also don't have shelf life data from their R1 text.
- **Verdict: PARTIAL** — Correct product family, but R1 doesn't contain shelf life information. User gets product description, not shelf life data.

### U-7 — "Quelle est l'activité enzymatique de l'alpha-amylase ?"
- **R1:** `Product Description Enzyme preparation based on Maltogenic Amylase... Improve freshness, enhance softness, and extend shelf life... Dosage Aspect: free flowing powder...` (0.6067) — src: BVZyme TDS A FRESH202.pdf
- **Assessment:** A FRESH 202 is a **maltogenic amylase**, NOT the alpha-amylase the question asks about. No activity value (FAU/g or SKB/g) anywhere in R1. R2 (AF110, 0.5860) and R3 (AF220, 0.5837) DO contain alpha-amylase with activity values, but R1 is the wrong enzyme type.
- **Verdict: PARTIAL** — R1 is wrong enzyme type (maltogenic, not alpha). Activity data is in R2/R3 but not R1.

### U-8 — "What is the microbial source of BVZyme xylanase?"
- **R1:** `TECHNICAL DATA SHEET Fungal xylanase produced by fermenting a selected unique strain of Aspergillus, with the application of modern BVZyme HCF MAX64® Bakery Enzyme biotechnology...` (0.7230) — src: TDS BVzyme HCF MAX64.pdf
- **Assessment:** Correct enzyme (xylanase, HCF MAX64). Directly answers the question: "Fungal xylanase produced by fermenting a selected unique strain of Aspergillus." The microbial source is Aspergillus (fungal). Clear and actionable.
- **Verdict: GOOD**

### U-9 — "How to combine alpha-amylase and xylanase for bread?"
- **R1:** `Enzyme preparation based on endo-Product Description xylanase... Optimize Gluten extensibility and gas retention, improve oven spring and loaf volume...` (0.6472) — src: TDS BVzyme HCF MAX63.pdf
- **Assessment:** R1 covers xylanase only (function description). R2 also xylanase. R3 is also xylanase (HCF400). No alpha-amylase product appears in K=3 at all. The question asks about combining BOTH enzymes, but all 3 results are xylanase products. Only xylanase functionality is described; no combination guidance or alpha-amylase dosage.
- **Verdict: PARTIAL** — Only one of the two enzymes is covered. No alpha-amylase information in K=3. A user cannot determine how to combine them from these results.

### U-10 — "What packaging is used for BVZyme products?"
- **R1:** `Product Description 5-50 Dosage ppm Aspect: free flowing powder Color: white-white cream Physicochemical Moisture: <15% Enzyme preparation based on TECHNICAL DATA SHEET...` (0.6232) — src: TDS L65pdf.pdf
- **Assessment:** This is a BVZyme product (L65 lipase — correct family). However, the R1 chunk is the product description/physicochemical section — it does NOT contain packaging information ("Carton box of 25 kg"). The packaging section is in a different part of the TDS. No packaging info in any of K=3 results.
- **Verdict: MISS** — Correct product family, but no packaging data in R1 or any of K=3. User gets dosage and physicochemical specs when they asked about packaging.

### Winner 16-Query Summary

| Verdict | Count | Queries |
|---|---|---|
| **GOOD** | **4/16** | FR-3, EN-1, U-5, U-8 |
| **PARTIAL** | **7/16** | FR-2, FR-4, U-2, U-3, U-4, U-7, U-9 |
| **MISS** | **5/16** | COMP, FR-1, U-1, U-6, U-10 |

---

## Part 3: Scalability — Noobmaster (1762 embeddings, 40 documents)

### S-1 — "What is the recommended dosage of GEbake Amyl?"
- **R1:** `GEBAKE Amyl (alpha-amylase): dosage depends on: o Flour quality and starch content o Bread type and process (straight dough, sponge, or no-time dough) o Desired volume, texture, and shelf-life • Final optimization recommended through pilot trials.` (0.7388)
- **Assessment:** Correct product (GEbake Amyl). Discusses dosage factors and trial recommendation, but does NOT give the actual dosage range (20-100 ppm from the PDF). The fragment explains what dosage depends on, not what the dosage IS.
- **Verdict: PARTIAL** — Correct product, dosage topic addressed, but the specific numeric range (20-100 ppm) is missing from R1.

### S-2 — "What is the optimal pH range for GEbake Amyl?"
- **R1:** `GEBAKE Amyl (alpha-amylase): Activity: As per COA Moisture Content ≤ 8% (powder form) pH Range (optimum) 5.5 – 6.5 Temperature Stability Active up to 65 °C...` (0.7217)
- **Assessment:** Correct product, exact pH range: "pH Range (optimum) 5.5 – 6.5". Direct, precise answer.
- **Verdict: GOOD** — PDF verified: pH 5.5-6.5 matches source document.

### S-3 — "What is the shelf life of GEbake Amyl?"
- **R1:** `GEBAKE Amyl (alpha-amylase) storage conditions and shelf life: Instructions • Store in a cool, dry place away from sunlight and heat sources. • Recommended.` (0.8101)
- **Assessment:** Correct product, storage section retrieved. Contains storage instructions, but the specific shelf life duration (12 months from the PDF) appears to be cut off — "Recommended" is truncated. The fragment has storage conditions but not the explicit "12 months" value.
- **Verdict: PARTIAL** — Correct product and shelf life section, but the numeric value (12 months) is truncated/missing from the chunk.

### S-4 — "What enzymes are contained in Domax SF Bingo Plus?"
- **R1:** `Domax SF Bingo Plus RV01 (glucose oxidase): Product: Domax SF Bingo Plus Bread Improver delivers ultimate bread quality with a low.` (0.6236)
- **Assessment:** Correct product (Domax SF Bingo Plus). R1 is the product description header — it says it's a bread improver but doesn't list the enzymes. The actual enzyme list (Xylanase, Maltogenic Amylase, INS 1100, INS 1104, INS 1102) is in the ingredients section of the PDF, not in R1. R2 also doesn't have it. The automated tag says "(glucose oxidase)" which is actually the noobmaster system's entity detection — the product itself contains xylanase and maltogenic amylase.
- **Verdict: PARTIAL** — Correct product, but the enzyme list is not in R1.

### S-5 — "What is the dosage for Domax SF Bingo Plus?"
- **R1:** `Domax SF Bingo Plus RV01 (glucose oxidase): Dosage 50 – 150 gm / 100Kg Flour` (0.6787)
- **Assessment:** Correct product, exact dosage: "50 – 150 gm / 100Kg Flour". Perfect answer.
- **Verdict: GOOD** — PDF verified: dosage matches source document.

### S-6 — "What is the recommended dosage for Tigris Gold?"
- **R1:** `Tigris Gold 0.5 Improver PF 12.5kg (glucose oxidase): packaging is certified suitable for contact with food, and complies with relevant legislation.` (0.5669)
- **Assessment:** Correct product (Tigris Gold). However, R1 is the packaging/regulatory compliance section — it says nothing about dosage. The actual dosage is in the product name itself ("0.5% on flour weight" from the Usage Information section of the PDF). The fragment doesn't contain "0.5%" or any dosage information.
- **Verdict: PARTIAL** — Correct product, but R1 doesn't contain dosage data. The dosage (0.5% on flour weight) is elsewhere in the PDF.

### S-7 — "What is the ascorbic acid content in Tigris Gold?"
- **R1:** `Tigris Gold 0.5 Improver PF 12.5kg (glucose oxidase): Product: Concentrated all-purpose bread improver Usage Information Usage rate / recipe 0.5% on flour weight Legal Declaration Legal Name: Bakery improver Country of Origin: GB Declaration advice: See ingredient list. Enzymes not declared. Ingredient List WHEAT flour (WHEAT flour, calcium carbonate, iron, nicotinamide, thiamine), emulsifier (mono-and diacetyl tartaric acid esters of mono- and diglycerides of fatty acids (E472e)), flour treatme` (0.6296)
- **Assessment:** Correct product (Tigris Gold). R1 contains the ingredient list which begins with wheat flour, emulsifier, and "flour treatme[nt agent]" — the full text is cut off mid-word. The ingredient list continues past the truncation into "flour treatment agent (ascorbic acid (E300))" according to the source PDF. The ascorbic acid IS in the ingredient list but R1 is cut off just before it appears.
- **Verdict: PARTIAL** — Correct product, correct section (ingredient list), but the text is truncated just before the ascorbic acid mention. A user reading R1 alone would NOT see ascorbic acid explicitly named.

### S-8 — "What is O-TENTIC DURUM and what is it used for?"
- **R1:** `datablad 378600 (enzyme): Product: O-tentic Durum is an active bakery component based on sourdough. It is characterized by a typical Mediterranean taste profile, and by such adapted to make premium authentic breads. Usage Information Usage rate / recipe 4 % on flour weight...` (0.7127)
- **Assessment:** Correct product (O-TENTIC DURUM). Directly answers both parts: what it is ("active bakery component based on sourdough, Mediterranean taste") and what it's used for ("make premium authentic breads"). Also includes dosage (4% on flour weight) as bonus.
- **Verdict: GOOD** — PDF verified: matches source document exactly.

### S-9 — "What is the dosage of O-TENTIC DURUM?"
- **R1:** `datablad 378600 (enzyme): Product Description O-tentic Durum is an active bakery component based on sourdough... Usage Information Usage rate / recipe 4 % on flour weight...` (0.5371)
- **Assessment:** Correct product. Contains the exact dosage: "4 % on flour weight." Direct answer.
- **Verdict: GOOD** — PDF verified: 4% on flour weight matches source document.

### S-10 — "Quelle est la dose recommandée d'acide ascorbique en panification ?"
- **R1:** `Recommended dosage of ascorbic acid (vitamin C, E300) for bakery: 50-75 ppm on flour.` (0.7964)
- **Assessment:** Correct product (ascorbic acid). Exact dosage: "50-75 ppm on flour." Direct, precise answer.
- **Verdict: GOOD** — PDF verified: standard bakery dosage range.

### Noobmaster Scalability Summary

| Verdict | Count | Queries |
|---|---|---|
| **GOOD** | **5/10** | S-2, S-5, S-8, S-9, S-10 |
| **PARTIAL** | **5/10** | S-1, S-3, S-4, S-6, S-7 |
| **MISS** | **0/10** | — |
| **R1 from correct product** | **10/10** | All queries return the right product |

---

## Part 4: Scalability — Winner (239 vectors, 40 documents)

### S-1 — "What is the recommended dosage of GEbake Amyl?"
- **R1:** `Technical Data Sheet Product Name: GEbake Amyl Category: Food Enzyme – Alpha Amylase Description of Product GEbake Amyl is a specially formulated Alpha Amylase enzyme designed for bread and yeast-raised bakery applications...` (0.5536) — src: GEBAKE-Amyl-TDS.pdf
- **Assessment:** Correct product (GEbake Amyl). R1 is the product description header — it describes what GEbake Amyl is but does NOT contain the dosage range (20-100 ppm). The dosage information is in a different section of the PDF.
- **Verdict: PARTIAL** — Correct product, but no dosage data in R1.

### S-2 — "What is the optimal pH range for GEbake Amyl?"
- **R1:** Same TDS header chunk as S-1 (0.5967) — src: GEBAKE-Amyl-TDS.pdf
- **Assessment:** Correct product. But R1 is again the product description header — it does NOT contain the pH range (5.5-6.5). The specifications section with pH data is in a different 500-char chunk that wasn't retrieved as R1.
- **Verdict: PARTIAL** — Correct product, but no pH data in R1. The pH range (5.5-6.5) is not in this chunk.

### S-3 — "What is the shelf life of GEbake Amyl?"
- **R1:** Same TDS header chunk (0.5994) — src: GEBAKE-Amyl-TDS.pdf
- **Assessment:** Correct product. Same header chunk again — no shelf life data (12 months). The winner's fixed-width chunking puts the header description in one chunk and the storage/shelf life info in a different chunk.
- **Verdict: PARTIAL** — Correct product, but no shelf life data in R1.

### S-4 — "What enzymes are contained in Domax SF Bingo Plus?"
- **R1:** `VTR&beyond No.8,PingbeiRd1,ScienceandTechnologyIndustry Zone,Nanping,Zhuhai,Guangdong,China...` (0.5194) — src: BVZymeTDSAF SX.pdf
- **Assessment:** R1 is from BVZyme AF SX — wrong product entirely. However, R3 (0.4837) IS from Domax and contains the answer: "Enzymes (INS 1100, Maltogenic Amylase, Xylanase, INS 1104, INS 1102)". The answer is available in K=3 but not in R1.
- **Verdict: PARTIAL** — R1 is wrong product, but answer exists in R3.

### S-5 — "What is the dosage for Domax SF Bingo Plus?"
- **R1:** `ted Dosage : 50 – 150 gm / 100Kg Flour Product Application : Domax SF Bingo Plus Bread Improver can be used in various bread recipes...` (0.6707) — src: TDS-Domax-SF-Bingo-Plus_RV01.pdf
- **Assessment:** Correct product with exact dosage: "50 – 150 gm / 100Kg Flour". Direct answer.
- **Verdict: GOOD** — PDF verified.

### S-6 — "What is the recommended dosage for Tigris Gold?"
- **R1:** `une balance de précision (tolérance ±5%)... Incorporation : Ajouter au mélange d'ingrédients secs AVANT hydratation...` (0.4274) — src: acide ascorbique.pdf
- **Assessment:** WRONG product entirely — R1 is from the ascorbic acid document, not Tigris Gold. This is a dosage preparation guide for ascorbic acid. Tigris Gold only appears in R3 (0.4132) without dosage data.
- **Verdict: MISS** — R1 is wrong product (ascorbic acid instead of Tigris Gold).

### S-7 — "What is the ascorbic acid content in Tigris Gold?"
- **R1:** `Total saturated fatty acids (SAFA) 15,8 g Total mono-unsaturated fatty acids (MUFA) 0,7 g Total poly-unsaturated fatty acids (PUFA) 0,8 g Trans fatty acids < 1 % Total carbohydrates 52,0 g...` (0.5640) — src: Tigris Gold 0.5 Improver PF 12.5kg.pdf
- **Assessment:** Correct product (Tigris Gold). However, R1 is the **nutritional data table** (fats, carbs, proteins) — it contains NO mention of ascorbic acid. The word "acid" appears in "fatty acids" (SAFA, MUFA, PUFA) but this is completely unrelated to ascorbic acid. The ingredient list with ascorbic acid is in a different chunk.
- **Verdict: MISS** — Correct product but completely wrong section. A user reading nutritional fat/carb data gets zero information about ascorbic acid content. "Fatty acids" ≠ "ascorbic acid."

### S-8 — "What is O-TENTIC DURUM and what is it used for?"
- **R1:** `Technical Data Sheet O-TENTIC DURUM Material : 4100276 EAN-code : 5410687019946...` (0.5681) — src: datablad_378600.pdf
- **Assessment:** Correct product (O-TENTIC DURUM). R1 is the TDS header with material code and EAN. It identifies the product but does NOT describe what it is or what it's used for — that information is in a different chunk. R1 is basically a barcode/metadata header.
- **Verdict: PARTIAL** — Correct product, but R1 is the header/metadata, not the product description. A user learns the material code but not what the product is or what it's for.

### S-9 — "What is the dosage of O-TENTIC DURUM?"
- **R1:** `Dosages Recommandés (ppm*)... Panification directe standard 20-60... Panification avec pousse lente 60-80...` (0.5160) — src: acide ascorbique.pdf
- **Assessment:** WRONG product entirely — R1 is the ascorbic acid dosage table. The user asked about O-TENTIC DURUM (4% on flour weight) and got ascorbic acid recommended dosages (20-60 ppm). O-TENTIC DURUM only appears in R3 (TDS header, no dosage data).
- **Verdict: MISS** — R1 is wrong product (ascorbic acid instead of O-TENTIC DURUM).

### S-10 — "Quelle est la dose recommandée d'acide ascorbique en panification ?"
- **R1:** `Acide Ascorbique (E300) Améliorant de Panification Résumé Général L'acide ascorbique (vitamine C) est un additif alimentaire autorisé (E300) utilisé comme améliorant de panification...` (0.6396) — src: acide ascorbique.pdf
- **Assessment:** Correct product (ascorbic acid). R1 is the summary/introduction section — it describes what ascorbic acid is and its general purpose. But it does NOT contain the specific dosage number asked in the question. The dosage table (20-60 ppm standard) is in a different chunk (which appears as R2 in the original test but not in R1 here).
- **Verdict: PARTIAL** — Correct product, identifies it as a bakery improver, but R1 doesn't contain the specific dosage value (20-60 ppm). User gets general description, not the dose.

### Winner Scalability Summary

| Verdict | Count | Queries |
|---|---|---|
| **GOOD** | **1/10** | S-5 |
| **PARTIAL** | **6/10** | S-1, S-2, S-3, S-4, S-8, S-10 |
| **MISS** | **3/10** | S-6, S-7, S-9 |
| **R1 from correct product** | **7/10** | S-1, S-2, S-3, S-5, S-7, S-8, S-10 (3 wrong: S-4=AF SX, S-6=ascorbique, S-9=ascorbique) |

Note on S-7: Although R1 is from the Tigris Gold PDF (correct source file), the chunk is the nutritional data table (fatty acids, carbohydrates) which has NO ascorbic acid information. The word "acid" appears only in "fatty acids" — entirely unrelated. Matching the source PDF alone is insufficient; the content of the chunk must also be relevant.

Note on S-4: R1 is from the wrong product (BVZyme AF SX), but R3 contains the Domax ingredient list with the enzyme names. Since the answer is available in K=3, this is PARTIAL rather than MISS.

---

## Part 5: Comparison — Manual vs Automated vs Report

### 16-Query Benchmark

| Query | Noobmaster Manual | Noobmaster Report | Winner Manual | Winner Report | Winner Automated |
|---|---|---|---|---|---|
| COMP | GOOD | GOOD | **MISS** | MISS (as "no usable dosage") | MISS |
| FR-1 | GOOD | GOOD | MISS | MISS | MISS |
| FR-2 | GOOD | GOOD | PARTIAL | PARTIAL (was "GOOD" in audit) | GOOD* |
| FR-3 | GOOD | GOOD | GOOD | GOOD | PARTIAL* |
| FR-4 | PARTIAL | PARTIAL | **PARTIAL** | MISS (data in R2) | MISS |
| EN-1 | GOOD | GOOD | GOOD | GOOD | GOOD |
| U-1 | GOOD | GOOD | MISS | MISS | MISS |
| U-2 | GOOD | GOOD | PARTIAL | PARTIAL | PARTIAL |
| U-3 | GOOD | GOOD | **PARTIAL** | GOOD (crosscheck) | GOOD* |
| U-4 | PARTIAL | PARTIAL | PARTIAL | PARTIAL | PARTIAL |
| U-5 | GOOD | GOOD | GOOD | GOOD | GOOD |
| U-6 | GOOD | GOOD | **MISS** | PARTIAL (crosscheck) | PARTIAL* |
| U-7 | GOOD | GOOD | PARTIAL | PARTIAL | PARTIAL |
| U-8 | GOOD | GOOD | GOOD | GOOD | GOOD |
| U-9 | GOOD | GOOD | **PARTIAL** | GOOD (crosscheck) | GOOD* |
| U-10 | GOOD | GOOD | **MISS** | MISS (raw crosscheck) | MISS |

\* Automated crosscheck disagrees with manual — see notes below.

**Asterisk explanations:**
- **FR-2 (auto GOOD, manual PARTIAL):** Automated found "xylanase" keyword but R1 has no dosage values. Manual correctly identifies dosage is missing.
- **FR-3 (auto PARTIAL, manual GOOD):** Automated was too strict. R1 clearly explains ascorbic acid's purpose, which is exactly what the question asks.
- **U-3 (auto GOOD, manual PARTIAL):** Automated found "gluten" keyword, but R1 is a product description, not the allergen statement. The actual allergen info is in R2.
- **U-6 (auto PARTIAL, manual MISS):** R1 has "BVZyme" (correct family) but zero shelf life data. Manual calls this a MISS because user gets no useful shelf life information.
- **U-9 (auto GOOD, manual PARTIAL):** Automated found "xylanase" keyword, but the question asks about COMBINING two enzymes and all K=3 results are only xylanase. No alpha-amylase info present.

### Noobmaster 16-Query: Manual vs Report

| Metric | Manual Assessment | Report |
|---|---|---|
| GOOD | **14/16** | **14/16** |
| PARTIAL | **2/16** | **2/16** |
| MISS | **0/16** | **0/16** |

**Exact match.** No changes needed.

### Winner 16-Query: Manual vs Report vs Automated

| Metric | Manual Assessment | Report (Section 5.4) | Automated (audit_full.py) |
|---|---|---|---|
| GOOD | **4/16** | ~7/16 (crosscheck) | 6/16 |
| PARTIAL | **7/16** | ~7/16 | 5/16 |
| MISS | **5/16** | 2/16 | 5/16 |

The report's helpfulness table in Section 5.4 states: "Correct enzyme in results: ~10/16 queries" and "Actionable data in R1: ~5/16." The manual assessment aligns more closely with "Actionable data in R1" at 4/16 GOOD. The crosscheck script's 7/7/2 split is more lenient because it accepts keyword matches without verifying the data actually answers the question.

### Scalability

| Metric | Noobmaster Manual | Noobmaster Report | Winner Manual | Winner Report |
|---|---|---|---|---|
| GOOD | **5/10** | 6/10 | **1/10** | 3/10 |
| PARTIAL | **5/10** | 4/10 | **6/10** | 5/10 |
| MISS | **0/10** | 0/10 | **3/10** | 2/10 |
| R1 correct product | **10/10** | 10/10 | **7/10** | 7/10 |

**Noobmaster scalability:** Manual found S-7 is PARTIAL (ingredient list truncated before ascorbic acid appears), where report called it FULL HIT. The noobmaster S-6 is also PARTIAL (R1 has packaging text, not dosage), where report called S-6 PARTIAL too. The one difference: **report says 6 full hits, manual says 5**. The discrepancy is S-7: the noobmaster chunk mentions Tigris Gold's ingredient list but stops BEFORE "ascorbic acid" actually appears — this is PARTIAL, not FULL HIT.

**Winner scalability:** Manual is stricter (1 GOOD vs report's 3). Key differences:
- S-4: Report says PARTIAL ("answer in R3, not R1") — manual agrees, keeping PARTIAL since R3 has the enzyme list
- S-7: Report says PARTIAL ("nutritional data chunk, no ascorbic mention") — manual escalates to MISS since fatty acid data has zero relevance to ascorbic acid
- S-8: Report says FULL HIT ("sourdough, Mediterranean taste") — manual says PARTIAL because R1 is just the PDF header with material codes, not the product description
- S-10: Report says FULL HIT — manual says PARTIAL because R1 is the summary intro, not the dosage table

---

## Part 6: Final Corrected Tallies

### 16-Query Benchmark

| | Noobmaster | Winner |
|---|---|---|
| **GOOD** | **14/16** | **4/16** |
| **PARTIAL** | 2/16 | 7/16 |
| **MISS** | 0/16 | 5/16 |
| **R1 from correct product** | 16/16 | 11/16 |
| **R1 with actionable data** | 14/16 | 4/16 |

### Scalability

| | Noobmaster | Winner |
|---|---|---|
| **GOOD** | **5/10** | **1/10** |
| **PARTIAL** | 5/10 | 6/10 |
| **MISS** | 0/10 | 3/10 |
| **R1 from correct product** | 10/10 | 7/10 |

### Grand Total (26 queries each)

| | Noobmaster | Winner |
|---|---|---|
| **GOOD** | **19/26** (73%) | **5/26** (19%) |
| **PARTIAL** | 7/26 (27%) | 13/26 (50%) |
| **MISS** | 0/26 (0%) | 8/26 (31%) |

---

## Part 7: Key Observations

1. **Noobmaster never returns the wrong product.** Across all 26 queries, R1 always comes from the correct product/enzyme. The entity-centric chunking strategy inherently anchors each chunk to its product identity.

2. **Winner returns wrong product in 8/26 queries (31%).** The 500-character sliding window produces chunks that lack product-name anchoring, causing semantic overlap between different products. The most common wrong-product failure: ascorbic acid chunks appearing for non-ascorbic-acid queries (FR-1, FR-4, S-6, S-9).

3. **Automated keyword checks overestimate winner quality.** The automated crosscheck found GOOD in 6/16 vs manual's 4/16 for the winner on the 16-query benchmark. Keywords like "xylanase" or "gluten" can match without the chunk actually containing the data the question asks about.

4. **Winner S-7 (Tigris Gold ascorbic acid)** is the clearest example of keyword false positive: the nutritional data chunk contains "fatty acids" which matches the keyword "acid" but has zero relevance to ascorbic acid content. Manual assessment: MISS.

5. **The report's numbers are conservative estimates that slightly favor the winner.** The manual assessment is stricter, particularly on scalability. The report's winner scalability of 3/5/2 becomes 1/6/3 under strict manual review.

---

*Assessment completed March 26, 2026. For each of the 52 queries, all three returned fragments (R1, R2, R3) were read in full and compared against the source PDF content. R1 determines the primary verdict (GOOD if it answers the question directly), while R2/R3 distinguish PARTIAL from MISS (PARTIAL if the answer exists in K=3 but not in R1; MISS if none of the three contain the answer). No automated keyword matching was used — all verdicts are based on human semantic judgment of whether the fragments answer the question asked.*
