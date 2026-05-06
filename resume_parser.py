import fitz  # PyMuPDF
import docx
import io
from utils import clean_text

def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from all pages of a PDF."""
    try:
        # Read the uploaded file into bytes
        file_bytes = uploaded_file.read()
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""

def extract_text_from_docx(uploaded_file) -> str:
    """Extract text from paragraphs and tables in a DOCX."""
    try:
        doc = docx.Document(io.BytesIO(uploaded_file.read()))
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    full_text.append(cell.text)
        return "\n".join(full_text)
    except Exception as e:
        print(f"Error extracting DOCX: {e}")
        return ""

def extract_text_from_txt(uploaded_file) -> str:
    """Extract text from a TXT file with fallback encoding."""
    try:
        content = uploaded_file.read()
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            return content.decode("latin-1")
    except Exception as e:
        print(f"Error extracting TXT: {e}")
        return ""

def extract_resume_text(uploaded_file) -> str:
    """Detect file type and extract text, then clean it."""
    filename = uploaded_file.name.lower()
    
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(uploaded_file)
    elif filename.endswith(".docx"):
        text = extract_text_from_docx(uploaded_file)
    elif filename.endswith(".txt"):
        text = extract_text_from_txt(uploaded_file)
    else:
        raise ValueError("Unsupported file format. Please upload PDF, DOCX, or TXT.")

    cleaned_text = clean_text(text)
    
    if len(cleaned_text) < 100:
        raise ValueError(
            "Could not extract enough text. If this is a scanned PDF, "
            "please upload a text-based resume or TXT/DOCX file."
        )
        
    return cleaned_text
