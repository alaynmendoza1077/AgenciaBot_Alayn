import os
import sys
import asyncio
import random
import requests
import uvicorn
import urllib.parse
from fastapi import FastAPI, Request, BackgroundTasks, Form
from fastapi.responses import PlainTextResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from twilio.rest import Client as TwilioClient
from dotenv import load_dotenv
from google import genai

# Módulos Propios
import carousel_engine
import video_engine
import agents
import scrapers

# Fix para duckduckgo_search en Windows
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

load_dotenv()

app = FastAPI(title="Anti Gravity Engine PRO")

# SERVIR IMÁGENES Y VIDEOS GENERADOS
for folder in ["carrusel_generado", "reels_generados", "audios_temporales", "music"]:
    if not os.path.exists(folder):
        os.makedirs(folder)

app.mount("/static", StaticFiles(directory="carrusel_generado"), name="static")
app.mount("/reels", StaticFiles(directory="reels_generados"), name="reels")

# MEMORIA TEMPORAL DE WHATSAPP
memoria_whatsapp = {}

def enviar_whatsapp_proactivo(to_number: str, body: str, media_url: str = None):
    """Envía un mensaje proactivo usando Twilio, soportando mensajes largos"""
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    from_whatsapp = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
    
    try:
        client = TwilioClient(sid, token)
        
        # Twilio tiene un límite estricto de 1600 caracteres.
        # Cortamos el mensaje en partes (chunks) seguras si es muy grande.
        max_length = 1500 
        chunks = [body[i:i+max_length] for i in range(0, len(body), max_length)]
        
        for index, chunk in enumerate(chunks):
            msg_args = {
                "body": chunk,
                "from_": from_whatsapp,
                "to": to_number
            }
            # Solo adjuntar media en el último mensaje para evitar spam de imágenes
            if media_url and index == len(chunks) - 1:
                msg_args["media_url"] = [media_url]
                
            client.messages.create(**msg_args)
            
        print(f"📨 WhatsApp(s) enviado(s) a {to_number}")
    except Exception as e:
        print(f"❌ Error enviando WhatsApp: {e}")

def procesar_audio_gemini(media_url: str):
    """Descarga el audio de WhatsApp usando credenciales de Twilio y lo transcribe con Gemini"""
    try:
        print(f"🎙️ [Voz IA] Procesando nota de voz desde: {media_url}")
        
        sid = os.getenv("TWILIO_ACCOUNT_SID")
        token = os.getenv("TWILIO_AUTH_TOKEN")
        
        response = requests.get(media_url, auth=(sid, token))
        
        if response.status_code != 200:
            print(f"❌ Error HTTP {response.status_code} al descargar audio.")
            return "Error al descargar el audio. Verifica las credenciales de Twilio."
            
        audio_path = "audios_temporales/voz_comando.ogg"
        with open(audio_path, "wb") as f:
            f.write(response.content)
            
        # NUEVO MÉTODO PARA GEMINI MULTIMODAL CON FILE API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        print("⏳ Subiendo audio a Gemini...")
        audio_file = client.files.upload(file=audio_path, config={'mime_type': 'audio/ogg'})
        
        prompt = "Haz una transcripción exacta de esta nota de voz. NO añadas introducciones ni saludos tuyos, solo el texto que ha dicho el usuario."
        
        response_ia = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[audio_file, prompt]
        )
        
        transcripcion = response_ia.text
        print(f"✅ [Voz IA] Transcripción exitosa: {transcripcion[:50]}...")
        
        # Limpiar archivo de Gemini para no llenar el almacenamiento
        client.files.delete(name=audio_file.name)
        
        return transcripcion
    except Exception as e:
        print(f"❌ Error procesando voz: {str(e)}")
        return f"Error de transcripción: {str(e)}"

def correr_flujo_carrusel(mensaje_original: str, sender_number: str):
    """Cerebro Principal: Pipeline Multimedia de Agencia"""
    print(f"🌟 [MOTOR PRINCIPAL] Iniciando generación multimedia para: {mensaje_original[:30]}...")
    
    es_link, texto_extraido = scrapers.analizar_enlace(mensaje_original)
    
    if es_link:
        if not texto_extraido or not texto_extraido.strip():
            enviar_whatsapp_proactivo(sender_number, "❌ No pude extraer información de ese link. Prueba con otro.")
            return
        contexto = agents.analizar_texto_profundo(texto_extraido)
        tema_sugerido = "Análisis de Video Pro"
    else:
        tema_sugerido = mensaje_original
        contexto = agents.investigar_tema(mensaje_original)
    
    diapositivas = agents.generar_diapositivas(tema_sugerido, contexto)
    
    if not diapositivas:
        enviar_whatsapp_proactivo(sender_number, "❌ Error al generar el guion del carrusel.")
        return

    rutas_imagenes = carousel_engine.generar_carrusel_completo(tema_sugerido, diapositivas)
    
    if rutas_imagenes:
        copy = agents.generar_copy_instagram(tema_sugerido, contexto)
        print("🎬 Generando Reel con música...")
        ruta_reel = video_engine.crear_reel_desde_carrusel(rutas_imagenes, tema_sugerido)
        
        # Obtener la URL base de Render o Ngrok desde una variable de entorno, si no existe usa una genérica
        base_url = os.getenv("RENDER_EXTERNAL_URL", "https://agenciabot-alayn.onrender.com")
        nombre_reel = os.path.basename(ruta_reel)
        nombre_imagen_portada = os.path.basename(rutas_imagenes[0])
        
        enlace_video = f"{base_url}/reels/{nombre_reel}"
        enlace_portada = f"{base_url}/static/{nombre_imagen_portada}"
        
        msg_fin = (
            f"✨ *¡TU CONTENIDO ESTÁ LISTO!* ✨\n\n"
            f"🎬 *Descarga tu Reel aquí:*\n{enlace_video}\n\n"
            f"📝 *Copy redacted:*\n\n{copy}"
        )
        enviar_whatsapp_proactivo(sender_number, msg_fin, media_url=enlace_portada)
        print("🎉 Proceso multimedia enviado a WhatsApp exitosamente.")
    else:
        enviar_whatsapp_proactivo(sender_number, "❌ Falló la generación de imágenes.")

@app.post("/whatsapp-webhook")
async def whatsapp_webhook(
    background_tasks: BackgroundTasks,
    Body: str = Form(None),
    From: str = Form(None),
    NumMedia: int = Form(0),
    MediaUrl0: str = Form(None),
    MediaContentType0: str = Form(None)
):
    sender_number = From
    incoming_msgBody = Body.strip() if Body else ""
    incoming_msgLower = incoming_msgBody.lower()
    
    print(f"💬 Mensaje de {sender_number}: {incoming_msgBody} (Media: {NumMedia})")
    
    # --- MODO 1: PROCESAMIENTO DE VOZ ---
    if NumMedia > 0 and MediaContentType0 and "audio" in MediaContentType0:
        enviar_whatsapp_proactivo(sender_number, "🎙️ Escuchando tu nota de voz...")
        # La transcripción se convierte en nuestro mensaje de entrada
        incoming_msgBody = procesar_audio_gemini(MediaUrl0) if MediaUrl0 else ""
        incoming_msgLower = incoming_msgBody.lower()

    if not incoming_msgBody:
        return PlainTextResponse("<Response/>", media_type="application/xml")

    if sender_number not in memoria_whatsapp:
        memoria_whatsapp[sender_number] = {"estado": "INICIO", "tema": ""}
    
    estado = memoria_whatsapp[sender_number]["estado"]
    
    # Manejo de YouTube
    if "youtube.com" in incoming_msgLower or "youtu.be" in incoming_msgLower:
        enviar_whatsapp_proactivo(sender_number, "🚀 Link detectado. Iniciando análisis profundo...")
        background_tasks.add_task(correr_flujo_carrusel, incoming_msgBody, sender_number)
        return PlainTextResponse("<Response/>", media_type="application/xml")

    # Si el mensaje es un error de descarga, no seguimos
    if incoming_msgBody.startswith("Error al descargar"):
        enviar_whatsapp_proactivo(sender_number, f"❌ {incoming_msgBody}")
        return PlainTextResponse("<Response/>", media_type="application/xml")

    if estado == "INICIO":
        memoria_whatsapp[sender_number]["tema"] = incoming_msgBody
        memoria_whatsapp[sender_number]["estado"] = "ESPERANDO_FORMATO"
        msg = (
            f"🤖 *Anti-Gravity Agency*\n\n"
            f"Tema: _{incoming_msgBody}_\n\n"
            f"¿Qué deseas generar?\n"
            f"1️⃣ Carrusel + Reel con Música\n"
            f"2️⃣ Solo Imagen Única\n\n"
            f"Responde con 1 o 2."
        )
        enviar_whatsapp_proactivo(sender_number, msg)
    elif estado == "ESPERANDO_FORMATO":
        if incoming_msgLower == "1":
            enviar_whatsapp_proactivo(sender_number, "✅ ¡Entendido! Procesando multimedia nivel agencia...")
            background_tasks.add_task(correr_flujo_carrusel, memoria_whatsapp[sender_number]["tema"], sender_number)
            del memoria_whatsapp[sender_number]
        else:
            enviar_whatsapp_proactivo(sender_number, "Por ahora solo la opción 1 está disponible. Elige 1 para continuar.")
            
    return PlainTextResponse("<Response/>", media_type="application/xml")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

