import fitz
import glob
pdfs = glob.glob(r"C:\Users\MSI\Desktop\sus\RagProject\*.pdf")
print(f"Found PDFs: {pdfs}")
doc = fitz.open(pdfs[0])
for page in doc:
    print(page.get_text())
