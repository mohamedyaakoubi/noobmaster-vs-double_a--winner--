"""
SCALABILITY TEST: Ingest new PDFs into BOTH systems and benchmark with new queries.
Tests how well each system handles previously unseen products/formats.
"""
import sys, os, shutil

# Step 1: Copy new PDFs to the original data folder
SCALE_DIR = r"C:\Users\MSI\Desktop\ARSII\Scalability_data"
PDF_DIR = r"C:\Users\MSI\Desktop\ARSII\rag\data_pdf"

new_pdfs = []
for f in os.listdir(SCALE_DIR):
    if f.endswith('.pdf'):
        src = os.path.join(SCALE_DIR, f)
        dst = os.path.join(PDF_DIR, f)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
            print(f"Copied: {f}")
            new_pdfs.append(f)
        else:
            print(f"Already exists: {f}")
            new_pdfs.append(f)

print(f"\nTotal new PDFs: {len(new_pdfs)}")
print("New PDFs are now in the data folder for ingestion.")
