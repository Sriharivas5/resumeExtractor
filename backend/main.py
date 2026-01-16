from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pdfplumber
import docx
import io
import traceback

# Import our modules
from models.resume import ResumeData
from extractors import (
    extract_personal_info, 
    extract_education,
    extract_experience, 
    extract_publications
)

app = FastAPI(title="Resume Parser API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from PDF or DOCX file"""
    content = file.file.read()
    
    if file.filename.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            text = ""
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text
    
    elif file.filename.endswith(".docx"):
        doc = docx.Document(io.BytesIO(content))
        return "\n".join([para.text for para in doc.paragraphs])
    
    else:
        raise ValueError("Unsupported file format. Use PDF or DOCX.")

@app.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):
    """Original endpoint for raw text extraction"""
    try:
        text = extract_text_from_file(file)
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    """New endpoint for structured resume parsing"""
    try:
        # Extract raw text
        raw_text = extract_text_from_file(file)
        
        # Extract structured information
        personal_info = extract_personal_info(raw_text)
        education_info = extract_education(raw_text)
        experience_info = extract_experience(raw_text)
        publications_info = extract_publications(raw_text)
        
        # Create response
        resume_data = ResumeData(
            personal=personal_info,
            education=education_info,
            experience=experience_info,
            publications=publications_info,
            raw_text=raw_text[:1000] + "..." if len(raw_text) > 1000 else raw_text
        )
        
        return resume_data.dict()
        
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        print(f"Error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "resume-parser"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)