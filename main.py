import base64
import io
import logging
from typing import Optional
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from PIL import Image
from transformers import AutoProcessor, AutoModelForVision2Seq
import numpy as np

# Logging konfigurieren
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI App initialisieren
app = FastAPI(
    title="DeepSeek OCR API",
    description="OCR-Service mit DeepSeek-OCR für mehrsprachige Texterkennung",
    version="1.0.0"
)

# CORS Middleware für Cross-Origin Requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Globale Variablen für das Modell
processor = None
model = None
device = None

class OCRRequest(BaseModel):
    image: str  # base64-kodiertes Bild

class OCRResponse(BaseModel):
    text: str
    confidence: Optional[float] = None
    language: Optional[str] = None
    processing_time: Optional[float] = None

def load_model():
    """Lädt das DeepSeek-OCR Modell beim Serverstart"""
    global processor, model, device
    
    try:
        logger.info("Lade DeepSeek-OCR Modell...")
        
        # Device-Auswahl für Apple Silicon
        if torch.backends.mps.is_available():
            device = "mps"
            logger.info("Verwende MPS (Apple Silicon GPU)")
        elif torch.cuda.is_available():
            device = "cuda"
            logger.info("Verwende CUDA GPU")
        else:
            device = "cpu"
            logger.info("Verwende CPU")
        
        # DeepSeek-OCR Modell laden
        model_name = "deepseek-ai/deepseek-ocr"
        
        processor = AutoProcessor.from_pretrained(
            model_name,
            trust_remote_code=True
        )
        
        model = AutoModelForVision2Seq.from_pretrained(
            model_name,
            trust_remote_code=True,
            torch_dtype=torch.float16 if device != "cpu" else torch.float32
        )
        
        model.to(device)
        model.eval()
        
        logger.info(f"Modell erfolgreich geladen auf {device}")
        
    except Exception as e:
        logger.error(f"Fehler beim Laden des Modells: {str(e)}")
        raise e

def decode_base64_image(base64_string: str) -> Image.Image:
    """Dekodiert ein base64-kodiertes Bild zu einem PIL Image"""
    try:
        # Entferne data URL prefix falls vorhanden
        if base64_string.startswith('data:image'):
            base64_string = base64_string.split(',')[1]
        
        # Dekodiere base64
        image_data = base64.b64decode(base64_string)
        
        # Erstelle PIL Image
        image = Image.open(io.BytesIO(image_data))
        
        # Konvertiere zu RGB falls nötig
        if image.mode != 'RGB':
            image = image.convert('RGB')
            
        return image
        
    except Exception as e:
        logger.error(f"Fehler beim Dekodieren des Bildes: {str(e)}")
        raise HTTPException(status_code=400, detail="Ungültiges base64-Bild")

def perform_ocr(image: Image.Image) -> str:
    """Führt OCR auf dem Bild durch"""
    global processor, model, device
    
    try:
        # Bild für das Modell vorbereiten
        inputs = processor(images=image, return_tensors="pt")
        
        # Auf Device verschieben
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # OCR durchführen
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=512,
                num_beams=3,
                early_stopping=True,
                do_sample=False
            )
        
        # Text dekodieren
        generated_text = processor.decode(outputs[0], skip_special_tokens=True)
        
        return generated_text.strip()
        
    except Exception as e:
        logger.error(f"Fehler bei der OCR-Verarbeitung: {str(e)}")
        raise HTTPException(status_code=500, detail="Fehler bei der OCR-Verarbeitung")

@app.on_event("startup")
async def startup_event():
    """Lädt das Modell beim Serverstart"""
    load_model()

@app.get("/")
async def health_check():
    """Health Check Endpoint"""
    return {
        "status": "healthy",
        "service": "DeepSeek OCR API",
        "version": "1.0.0",
        "device": device
    }

@app.post("/ocr", response_model=OCRResponse)
async def ocr_endpoint(request: OCRRequest):
    """
    OCR Endpoint für Texterkennung aus Bildern
    
    Args:
        request: OCRRequest mit base64-kodiertem Bild
        
    Returns:
        OCRResponse mit erkanntem Text und Metadaten
    """
    import time
    start_time = time.time()
    
    try:
        # Base64-Bild dekodieren
        image = decode_base64_image(request.image)
        
        # OCR durchführen
        text = perform_ocr(image)
        
        processing_time = time.time() - start_time
        
        logger.info(f"OCR erfolgreich durchgeführt in {processing_time:.2f}s")
        
        return OCRResponse(
            text=text,
            processing_time=round(processing_time, 2),
            language="auto-detected"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unerwarteter Fehler: {str(e)}")
        raise HTTPException(status_code=500, detail="Interner Serverfehler")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
