import requests
from youtube_transcript_api import YouTubeTranscriptApi
import trafilatura
from bs4 import BeautifulSoup
import re

import yt_dlp

def extraer_texto_youtube(url: str) -> str:
    """Extrae los subtítulos o la descripción detallada de un video de YouTube."""
    try:
        print(f"📡 [Scraper Pro] Intentando extraer información de YouTube: {url}")
        
        # 1. Intentar Subtítulos con la librería estándar (Rápido)
        video_id = None
        if "v=" in url:
            video_id = url.split("v=")[1].split("&")[0]
        elif "youtu.be/" in url:
            video_id = url.split("youtu.be/")[1].split("?")[0]
            
        texto_final = ""
        
        if video_id:
            try:
                print("📝 Intentando obtener subtítulos...")
                transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['es', 'en', 'es-419', 'en-US'])
                texto_final = " ".join([t['text'] for t in transcript])
                print("✅ [Scraper] Subtítulos obtenidos.")
            except Exception as e:
                print(f"⚠️ No se pudieron obtener subtítulos: {e}")
        
        # 2. FALLBACK ROBUSTO: Si no hay subtítulos, usar YT-DLP para descripción y metadatos
        if not texto_final:
            print("🚀 Iniciando Motor de Respaldo YT-DLP para metadatos...")
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'skip_download': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                titulo = info.get('title', '')
                descripcion = info.get('description', '')
                tags = ", ".join(info.get('tags', []))
                
                texto_final = f"TÍTULO: {titulo}\n\nDESCRIPCIÓN: {descripcion}\n\nTAGS: {tags}"
                print("✅ [Scraper] Metadatos y descripción extraídos con YT-DLP.")

        return texto_final[:20000] # Ventana amplia para Gemini
        
    except Exception as e:
        print(f"❌ Error fatal en Scraper YouTube: {e}")
        return ""

def extraer_texto_web(url: str) -> str:
    """Extrae el contenido principal de texto de un artículo web o blog."""
    try:
        print(f"📡 [Scraper] Extrayendo artículo de la web: {url}")
        
        downloaded = trafilatura.fetch_url(url)
        if downloaded is None:
            # Plan B: Usar requests básico
            response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
            soup = BeautifulSoup(response.text, 'html.parser')
            texto = ' '.join(p.get_text() for p in soup.find_all('p'))
        else:
            texto = trafilatura.extract(downloaded)
            
        if not texto:
            return "No se pudo extraer el contenido de la URL."
            
        print("✅ [Scraper] Contenido web extraído con éxito.")
        return texto[:15000]
        
    except Exception as e:
        print(f"❌ Error al extraer sitio web: {e}")
        return f"Error al extraer la URL: {e}"

def analizar_enlace(texto_usuario: str):
    """Detecta si el usuario envió un enlace y extrae su contenido.
    Retorna (es_url: bool, contexto_extraido: str)
    """
    # Expresión regular para encontrar URLs
    urls = re.findall(r'(https?://[^\s]+)', texto_usuario)
    
    if not urls:
        return False, ""
        
    url_principal = urls[0]
    
    if "youtube.com" in url_principal or "youtu.be" in url_principal:
        return True, extraer_texto_youtube(url_principal)
    else:
        return True, extraer_texto_web(url_principal)
