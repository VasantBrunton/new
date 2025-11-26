"""
PDF and text extraction utilities
"""

def extract_text_from_pdf(file):
    """
    Extract text content from PDF file
    Falls back to error message if PyPDF2 not available
    """
    try:
        from PyPDF2 import PdfReader

        pdf_reader = PdfReader(file)
        text_content = []

        for page in pdf_reader.pages:
            text = page.extract_text()
            if text:
                text_content.append(text)

        return "\n\n".join(text_content)

    except ImportError:
        return "Error: PyPDF2 not installed. Run: pip install PyPDF2"
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"


def extract_text_from_file(uploaded_file):
    """
    Extract text from uploaded file based on type
    Supports: PDF, TXT, plain text
    """
    file_type = uploaded_file.type
    filename = uploaded_file.name.lower()

    # PDF files
    if file_type == "application/pdf" or filename.endswith('.pdf'):
        return extract_text_from_pdf(uploaded_file)

    # Text files
    elif file_type == "text/plain" or filename.endswith('.txt'):
        try:
            return uploaded_file.read().decode('utf-8')
        except Exception as e:
            return f"Error reading text file: {str(e)}"

    # DOCX files (optional - requires python-docx)
    elif filename.endswith('.docx'):
        try:
            from docx import Document
            doc = Document(uploaded_file)
            return "\n\n".join([para.text for para in doc.paragraphs if para.text])
        except ImportError:
            return "Error: python-docx not installed. Run: pip install python-docx"
        except Exception as e:
            return f"Error reading DOCX: {str(e)}"

    else:
        return "Unsupported file type. Please upload PDF, TXT, or DOCX files."


def get_text_preview(text, max_length=500):
    """Get a preview of text content"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."
