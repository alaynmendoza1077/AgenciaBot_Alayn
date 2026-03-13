import os
import random
import requests
from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip

def preparar_musica_por_defecto():
    """Descarga pistas de música royalty-free básicas si la carpeta está vacía."""
    musica_dir = "music"
    if not os.path.exists(musica_dir):
        os.makedirs(musica_dir)
        
    pistas_actuales = [f for f in os.listdir(musica_dir) if f.endswith('.mp3')]
    
    if len(pistas_actuales) == 0:
        print("🎵 Carpeta de música vacía. Descargando pistas sin copyright por defecto...")
        # URLs de audios mp3 directos públicos (Pixabay en raw url direct downloads)
        tracks = {
            "lofi_chill.mp3": "https://cdn.pixabay.com/download/audio/2022/05/27/audio_1808fbf07a.mp3",
            "epic_cinematic.mp3": "https://cdn.pixabay.com/download/audio/2022/01/18/audio_d0a13f69d2.mp3",
            "upbeat_corporate.mp3": "https://cdn.pixabay.com/download/audio/2022/10/25/audio_10fcacc903.mp3"
        }
        
        for nombre, url in tracks.items():
            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                response = requests.get(url, headers=headers, allow_redirects=True)
                if response.status_code == 200:
                    with open(os.path.join(musica_dir, nombre), 'wb') as f:
                        f.write(response.content)
                    print(f"✅ Pista descargada: {nombre}")
                else:
                    print(f"❌ Error HTTP {response.status_code} descargando {nombre}")
            except Exception as e:
                print(f"❌ Error descargando {nombre}: {e}")

def obtener_musica_aleatoria():
    """Selecciona un archivo .mp3 aleatorio de la carpeta 'music'."""
    preparar_musica_por_defecto()
    musica_dir = "music"
    archivos_mp3 = [f for f in os.listdir(musica_dir) if f.endswith('.mp3')]
    
    if not archivos_mp3:
        print("⚠️ No hay archivos .mp3. El video se generará sin audio.")
        return None
        
    pista_elegida = random.choice(archivos_mp3)
    return os.path.join(musica_dir, pista_elegida)

def crear_reel_desde_carrusel(rutas_imagenes: list, tema: str):
    """
    Toma las 5 imágenes del carrusel y las convierte en un video .mp4 con música de fondo.
    """
    try:
        print(f"🎬 [Video Engine] Iniciando ensamblaje de Reel para: {tema}")
        
        if not rutas_imagenes:
            print("❌ No hay imágenes para el video.")
            return None
            
        clips = []
        for img_path in rutas_imagenes:
            # Cada imagen dura 4 segundos
            # Animación simple: fadein y fadeout (2 seg total de transición)
            clip = ImageClip(img_path).set_duration(4).crossfadein(0.5).crossfadeout(0.5)
            clips.append(clip)
            
        # Unir clips en un solo video
        video_final = concatenate_videoclips(clips, method="compose")
        
        # 2. SELECCIÓN DE MÚSICA DE FONDO
        archivo_musica = obtener_musica_aleatoria()

        if archivo_musica:
            audio = AudioFileClip(archivo_musica)
            # Cortar audio si es más largo que el video, o ponerlo en loop
            if audio.duration < video_final.duration:
                audio = audio.loop(duration=video_final.duration)
            else:
                audio = audio.subclip(0, video_final.duration)
            
            video_final = video_final.set_audio(audio)
            
        # 3. GUARDAR RESULTADO
        if not os.path.exists("reels_generados"):
            os.makedirs("reels_generados")
            
        nombre_video = f"reels_generados/reel_{tema[:15].replace(' ', '_')}_{random.randint(100,999)}.mp4"
        
        # Renderizado optimizado para Instagram (h264)
        video_final.write_videofile(nombre_video, fps=24, codec="libx264", audio_codec="aac")
        
        print(f"✅ [Video Engine] Reel guardado con éxito: {nombre_video}")
        return nombre_video
        
    except Exception as e:
        print(f"❌ Error en Motor de Video: {e}")
        return None
