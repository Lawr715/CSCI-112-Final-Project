import pypdf
import sys

# Set stdout to use utf-8 to avoid encoding errors
sys.stdout.reconfigure(encoding='utf-8')

def read_pdf(file_path, limit_pages=50):
    try:
        reader = pypdf.PdfReader(file_path)
        text = ""
        num_pages = len(reader.pages)
        print(f"Total Pages: {num_pages}")
        
        pages_to_read = min(num_pages, limit_pages)
        for i in range(pages_to_read):
            text += f"--- Page {i+1} ---\n"
            text += reader.pages[i].extract_text() + "\n"
        print(text)
    except Exception as e:
        print(f"Error reading PDF: {e}")

if __name__ == "__main__":
    # Reading the new 19MB PDF, limited to first 50 pages for speed/context
    read_pdf("dynamodb-local.pdf")
