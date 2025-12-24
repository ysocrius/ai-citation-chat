import os
from fastapi import APIRouter
from fastapi.responses import FileResponse
from reportlab.pdfgen import canvas

router = APIRouter()

ASSETS_DIR = "assets"
os.makedirs(ASSETS_DIR, exist_ok=True)
SAMPLE_PDF_PATH = os.path.join(ASSETS_DIR, "sample.pdf")

def create_sample_pdf():
    if not os.path.exists(SAMPLE_PDF_PATH):
        c = canvas.Canvas(SAMPLE_PDF_PATH)
        
        # Page 1 - Introduction
        c.drawString(100, 750, "CalQuity AI Search - Sample Document")
        c.drawString(100, 730, "-----------------------------------")
        c.drawString(100, 700, "This is a sample PDF document for RAG testing.")
        c.drawString(100, 680, "")
        c.drawString(100, 660, "Section 1: Introduction to Generative UI")
        c.drawString(100, 640, "Generative UI is an emerging field in artificial intelligence")
        c.drawString(100, 620, "that focuses on dynamically creating user interface components")
        c.drawString(100, 600, "based on user queries and context. Unlike traditional static UIs,")
        c.drawString(100, 580, "generative UI can adapt in real-time to user needs.")
        c.drawString(100, 560, "")
        c.drawString(100, 540, "Key benefits include:")
        c.drawString(100, 520, "- Dynamic content generation")
        c.drawString(100, 500, "- Context-aware interfaces")
        c.drawString(100, 480, "- Improved user experience")
        c.drawString(100, 460, "- Personalized interactions")
        c.showPage()
        
        # Page 2 - Technical Details
        c.drawString(100, 750, "Section 2: Technical Architecture")
        c.drawString(100, 730, "-----------------------------------")
        c.drawString(100, 710, "")
        c.drawString(100, 690, "RAG (Retrieval-Augmented Generation) combines the power")
        c.drawString(100, 670, "of large language models with real-time document retrieval.")
        c.drawString(100, 650, "This approach allows AI systems to provide accurate,")
        c.drawString(100, 630, "context-aware responses based on specific documents.")
        c.drawString(100, 610, "")
        c.drawString(100, 590, "The process involves:")
        c.drawString(100, 570, "1. Document ingestion and processing")
        c.drawString(100, 550, "2. Query understanding and retrieval")
        c.drawString(100, 530, "3. Context injection into LLM prompts")
        c.drawString(100, 510, "4. Response generation with citations")
        c.drawString(100, 490, "")
        c.drawString(100, 470, "This ensures responses are grounded in actual documents")
        c.drawString(100, 450, "rather than relying solely on pre-trained knowledge.")
        c.showPage()
        
        # Page 3 - Implementation
        c.drawString(100, 750, "Section 3: Implementation Best Practices")
        c.drawString(100, 730, "-----------------------------------")
        c.drawString(100, 710, "")
        c.drawString(100, 690, "When building generative UI systems with RAG:")
        c.drawString(100, 670, "")
        c.drawString(100, 650, "1. Always cite sources with page numbers")
        c.drawString(100, 630, "2. Stream responses for better user experience")
        c.drawString(100, 610, "3. Implement proper error handling")
        c.drawString(100, 590, "4. Use semantic chunking for large documents")
        c.drawString(100, 570, "5. Add visual feedback during processing")
        c.drawString(100, 550, "")
        c.drawString(100, 530, "Future enhancements could include:")
        c.drawString(100, 510, "- Multi-document retrieval")
        c.drawString(100, 490, "- Advanced filtering and ranking")
        c.drawString(100, 470, "- Interactive visualizations")
        c.drawString(100, 450, "- Real-time collaboration features")
        c.showPage()
        
        c.save()

# Ensure sample PDF exists on startup
create_sample_pdf()

def get_pdf_text(filename: str):
    file_path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(file_path):
        return None
    
    try:
        import PyPDF2
        pages = []
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                # Add implicit page marker for the LLM to context
                pages.append(f"<<Page {i+1}>>\n{text}")
        return "\n\n".join(pages)
    except Exception:
        return None

@router.get("/api/pdf/{filename}")
async def get_pdf(filename: str):
    # In a real app, validate filename to prevent directory traversal
    file_path = os.path.join(ASSETS_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="application/pdf")
    return {"error": "File not found"}

@router.get("/api/pdf/{filename}/extract")
async def extract_pdf_text(filename: str):
    file_path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(file_path):
        return {"error": "File not found"}
    
    try:
        import PyPDF2
        metadata = {}
        pages = []
        
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            metadata = reader.metadata
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                pages.append({
                    "page": i + 1,
                    "text": text
                })
                
        return {
            "filename": filename,
            "metadata": metadata,
            "page_count": len(pages),
            "content": pages
        }
    except Exception as e:
        return {"error": str(e)}
