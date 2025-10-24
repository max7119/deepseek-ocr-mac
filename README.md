# DeepSeek OCR API

Ein FastAPI-basierter OCR-Service mit DeepSeek-OCR für mehrsprachige Texterkennung, optimiert für Apple Silicon (M4 Pro Chip).

## 🚀 Features

- **REST API**: Einfacher POST-Endpoint für OCR-Verarbeitung
- **DeepSeek-OCR**: Moderne OCR-Engine mit kontextueller Kompression
- **Mehrsprachig**: Unterstützt Deutsch, Englisch und weitere Sprachen
- **Apple Silicon**: Optimiert für M4 Pro Chip mit MPS-Unterstützung
- **Base64-Input**: Direkte Verarbeitung von base64-kodierten Bildern
- **Health Check**: Status-Endpoint für Monitoring

## 📋 Voraussetzungen

- Python 3.12.9
- macOS mit Apple Silicon (M4 Pro Chip empfohlen)
- Mindestens 8GB RAM (für Modell-Loading)
- Internetverbindung (für Modell-Download)

## 🛠️ Installation

### 1. Repository klonen
```bash
git clone <repository-url>
cd deepseek-ocr
```

### 2. Virtuelle Umgebung erstellen
```bash
python3.12 -m venv venv
source venv/bin/activate
```

### 3. Dependencies installieren
```bash
pip install -r requirements.txt
```

### 4. Server starten
```bash
python main.py
```

Der Server läuft standardmäßig auf `http://localhost:8000`

## 📖 API Dokumentation

### Health Check
```http
GET /
```

**Response:**
```json
{
  "status": "healthy",
  "service": "DeepSeek OCR API",
  "version": "1.0.0",
  "device": "mps"
}
```

### OCR Endpoint
```http
POST /ocr
```

**Request Body:**
```json
{
  "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA..."
}
```

**Response:**
```json
{
  "text": "Erkannter Text aus dem Bild",
  "confidence": null,
  "language": "auto-detected",
  "processing_time": 2.34
}
```

## 🧪 Testing

Führen Sie das Test-Skript aus:

```bash
python test_ocr.py
```

Das Skript testet:
- Health Check Endpoint
- OCR-Verarbeitung mit Test-Bildern
- Fehlerbehandlung bei ungültigen Requests

## 🔧 Konfiguration

### Umgebungsvariablen (config.env)
```env
# Server Konfiguration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Modell Konfiguration
MODEL_NAME=deepseek-ai/deepseek-ocr
MAX_LENGTH=512
NUM_BEAMS=3

# Logging
LOG_LEVEL=INFO

# CORS Einstellungen
CORS_ORIGINS=*
```

### Hardware-Optimierung

Das System erkennt automatisch die beste verfügbare Hardware:
- **MPS** (Apple Silicon GPU) - Empfohlen für M4 Pro
- **CUDA** (NVIDIA GPU) - Falls verfügbar
- **CPU** - Fallback-Option

## 📁 Projektstruktur

```
project/
├── main.py              # FastAPI Hauptanwendung
├── requirements.txt     # Python Dependencies
├── config.env          # Umgebungsvariablen
├── test_ocr.py         # Test-Skript
└── README.md           # Diese Datei
```

## 🔍 Verwendung

### Beispiel mit curl
```bash
# Health Check
curl http://localhost:8000/

# OCR Request
curl -X POST "http://localhost:8000/ocr" \
     -H "Content-Type: application/json" \
     -d '{"image": "base64_encoded_image_data"}'
```

### Beispiel mit Python
```python
import requests
import base64

# Bild laden und zu base64 konvertieren
with open("image.png", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# OCR Request
response = requests.post(
    "http://localhost:8000/ocr",
    json={"image": image_data}
)

result = response.json()
print(f"Erkannter Text: {result['text']}")
```

## ⚡ Performance

- **Modell-Loading**: ~30-60 Sekunden beim ersten Start
- **OCR-Verarbeitung**: ~1-5 Sekunden pro Bild (abhängig von Größe und Komplexität)
- **Speicherverbrauch**: ~4-6GB RAM für das Modell
- **Unterstützte Formate**: PNG, JPEG, GIF, BMP

## 🐛 Troubleshooting

### Häufige Probleme

1. **Modell-Download fehlgeschlagen**
   ```bash
   # Hugging Face Token setzen (optional)
   export HF_TOKEN=your_token_here
   ```

2. **MPS nicht verfügbar**
   - Stellen Sie sicher, dass Sie macOS mit Apple Silicon verwenden
   - PyTorch MPS-Unterstützung ist automatisch aktiviert

3. **Speicherfehler**
   - Schließen Sie andere Anwendungen
   - Verwenden Sie CPU-Modus als Fallback

### Logs überprüfen
```bash
# Server-Logs anzeigen
python main.py
```

## 📝 Lizenz

Dieses Projekt verwendet das DeepSeek-OCR Modell von DeepSeek AI.

## 🤝 Beitragen

1. Fork das Repository
2. Erstellen Sie einen Feature-Branch
3. Committen Sie Ihre Änderungen
4. Erstellen Sie einen Pull Request

## 📞 Support

Bei Problemen oder Fragen:
- Erstellen Sie ein Issue im Repository
- Überprüfen Sie die Logs für detaillierte Fehlermeldungen
- Stellen Sie sicher, dass alle Dependencies korrekt installiert sind
