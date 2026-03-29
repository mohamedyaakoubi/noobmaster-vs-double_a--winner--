"""Peek at the new scalability PDFs to understand their content."""
import pdfplumber, os, warnings
warnings.filterwarnings("ignore")

PDF_DIR = r"C:\Users\MSI\Desktop\ARSII\Scalability_data"

for f in sorted(os.listdir(PDF_DIR)):
    if not f.endswith('.pdf'):
        continue
    print("=" * 90)
    print(f"FILE: {f}")
    print("=" * 90)
    try:
        with pdfplumber.open(os.path.join(PDF_DIR, f)) as pdf:
            for i, page in enumerate(pdf.pages[:3]):  # first 3 pages
                text = page.extract_text()
                if text:
                    print(f"\n--- Page {i+1} (first 1500 chars) ---")
                    print(text[:1500])
    except Exception as e:
        print(f"  ERROR: {e}")
    print("\n")
