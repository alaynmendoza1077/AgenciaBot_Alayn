import requests
import random
import os

# ¡¡NOTA ALAYN!!: Necesitarás poner tu PEXELS_API_KEY en el archivo .env
# Puedes sacarla gratis aquí: https://www.pexels.com/api/

def descargar_video_pexels(palabra_clave="nature", output_path="broll_vertical.mp4"):
    """Busca y descarga un video vertical de Pexels basado en una palabra clave"""
    print(f"🎥 [Agente de Video] Buscando material visual para: '{palabra_clave}'...")
    
    api_key = os.getenv("PEXELS_API_KEY")
    if not api_key:
        print("⚠️ Advertencia: No hay PEXELS_API_KEY en .env. Usaremos el video por defecto.")
        return False
        
    url = f"https://api.pexels.com/videos/search?query={palabra_clave}&orientation=portrait&size=medium&per_page=15"
    headers = {"Authorization": api_key}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        videos = data.get('videos', [])
        if not videos:
            print(f"⚠️ Pexels no encontró videos verticales para '{palabra_clave}'. Buscando genérico...")
            url = f"https://api.pexels.com/videos/search?query=abstract&orientation=portrait&size=medium&per_page=15"
            response = requests.get(url, headers=headers)
            data = response.json()
            videos = data.get('videos', [])
            
        if videos:
            # Seleccionar un video aleatorio de los resultados para que no sean iguales siempre
            video_elegido = random.choice(videos)
            
            # Pexels da varias resoluciones, buscamos una HD que sea MP4
            video_files = video_elegido.get('video_files', [])
            enlace_descarga = None
            
            for file in video_files:
                if file['file_type'] == 'video/mp4' and (file['height'] >= 1080 or file['width'] >= 720):
                    enlace_descarga = file['link']
                    break
                    
            # Si no encontró uno HD, agarra el primero
            if not enlace_descarga and video_files:
                enlace_descarga = video_files[0]['link']
                
            if enlace_descarga:
                print("📥 Descargando video desde Pexels...")
                video_data = requests.get(enlace_descarga)
                with open(output_path, 'wb') as f:
                    f.write(video_data.content)
                print("✅ Video descargado con éxito!")
                return True
                
        print("❌ No se pudo encontrar ningún enlace útil en Pexels.")
        return False
        
    except Exception as e:
        print(f"❌ Error al contactar Pexels: {e}")
        return False
