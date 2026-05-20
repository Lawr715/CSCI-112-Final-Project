import pypdf
import sys

# Set stdout to use utf-8 to avoid encoding errors with special characters
sys.stdout.reconfigure(encoding='utf-8')

def read_pdf(file_path):
    try:
        reader = pypdf.PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        print(text)
    except Exception as e:
        print(f"Error reading PDF: {e}")

if __name__ == "__main__":
    read_pdf("CSCI 112 Final Project AY 2025-26-2.pdf")
