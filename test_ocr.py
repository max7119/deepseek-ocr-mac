#!/usr/bin/env python3
"""
Test-Skript für die DeepSeek OCR API
Testet die API-Endpoints mit verschiedenen Bildern
"""

import base64
import requests
import json
import time
from pathlib import Path
from PIL import Image
import io

# API Konfiguration
API_BASE_URL = "http://localhost:8000"
OCR_ENDPOINT = f"{API_BASE_URL}/ocr"
HEALTH_ENDPOINT = f"{API_BASE_URL}/"

def image_to_base64(image_path: str) -> str:
    """Konvertiert ein Bild zu base64"""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        print(f"Fehler beim Laden des Bildes {image_path}: {e}")
        return None

def create_test_image(text: str, filename: str = "test_image.png"):
    """Erstellt ein Test-Bild mit Text"""
    try:
        # Einfaches Test-Bild erstellen
        img = Image.new('RGB', (400, 100), color='white')
        
        # Text auf Bild zeichnen (vereinfacht)
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(img)
        
        try:
            # Versuche eine Standard-Schriftart zu verwenden
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            # Fallback zu Standard-Schriftart
            font = ImageFont.load_default()
        
        draw.text((10, 30), text, fill='black', font=font)
        img.save(filename)
        print(f"Test-Bild erstellt: {filename}")
        return filename
    except Exception as e:
        print(f"Fehler beim Erstellen des Test-Bildes: {e}")
        return None

def test_health_check():
    """Testet den Health Check Endpoint"""
    print("\n=== Health Check Test ===")
    try:
        response = requests.get(HEALTH_ENDPOINT, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health Check erfolgreich: {data}")
            return True
        else:
            print(f"❌ Health Check fehlgeschlagen: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health Check Fehler: {e}")
        return False

def test_ocr_endpoint(image_path: str):
    """Testet den OCR Endpoint mit einem Bild"""
    print(f"\n=== OCR Test mit {image_path} ===")
    
    # Bild zu base64 konvertieren
    base64_image = image_to_base64(image_path)
    if not base64_image:
        return False
    
    # API Request vorbereiten
    payload = {
        "image": base64_image
    }
    
    try:
        print("Sende OCR Request...")
        start_time = time.time()
        
        response = requests.post(
            OCR_ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        request_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ OCR erfolgreich!")
            print(f"📝 Erkannt Text: {data.get('text', 'Kein Text erkannt')}")
            print(f"⏱️  Verarbeitungszeit: {data.get('processing_time', 'N/A')}s")
            print(f"🌐 Sprache: {data.get('language', 'N/A')}")
            print(f"🔄 Request-Zeit: {request_time:.2f}s")
            return True
        else:
            print(f"❌ OCR fehlgeschlagen: {response.status_code}")
            print(f"Fehler: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ OCR Request Fehler: {e}")
        return False

def test_invalid_request():
    """Testet ungültige Requests"""
    print("\n=== Invalid Request Test ===")
    
    # Test mit ungültigem base64
    invalid_payload = {
        "image": "invalid_base64_string"
    }
    
    try:
        response = requests.post(
            OCR_ENDPOINT,
            json=invalid_payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 400:
            print("✅ Ungültiger Request korrekt abgelehnt")
            return True
        else:
            print(f"❌ Ungültiger Request nicht korrekt behandelt: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Invalid Request Test Fehler: {e}")
        return False

def main():
    """Hauptfunktion für alle Tests"""
    print("🚀 Starte DeepSeek OCR API Tests")
    print("=" * 50)
    
    # Health Check Test
    if not test_health_check():
        print("❌ Server ist nicht erreichbar. Bitte starten Sie den Server mit: python main.py")
        return
    
    # Test-Bilder erstellen
    test_images = []
    
    # Einfaches Test-Bild mit englischem Text
    eng_image = create_test_image("Hello World! This is a test.")
    if eng_image:
        test_images.append(eng_image)
    
    # Test-Bild mit deutschem Text
    de_image = create_test_image("Hallo Welt! Dies ist ein Test.")
    if de_image:
        test_images.append(de_image)
    
    # OCR Tests mit erstellten Bildern
    success_count = 0
    total_tests = len(test_images) + 1  # +1 für invalid request test
    
    for image_path in test_images:
        if test_ocr_endpoint(image_path):
            success_count += 1
    
    # Invalid Request Test
    if test_invalid_request():
        success_count += 1
    
    # Zusammenfassung
    print("\n" + "=" * 50)
    print(f"📊 Test-Zusammenfassung: {success_count}/{total_tests} Tests erfolgreich")
    
    if success_count == total_tests:
        print("🎉 Alle Tests erfolgreich!")
    else:
        print("⚠️  Einige Tests fehlgeschlagen")
    
    # Cleanup
    for image_path in test_images:
        try:
            Path(image_path).unlink()
            print(f"🗑️  Test-Bild gelöscht: {image_path}")
        except:
            pass

if __name__ == "__main__":
    main()
