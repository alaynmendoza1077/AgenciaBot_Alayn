import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps
from google import genai
from dotenv import load_dotenv

load_dotenv()

# CONFIGURACIÓN DE GEMINI IMAGEN
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# CATÁLOGO DE ESTILOS DINÁMICOS (MOODS)
ESTILOS = {
    "DARK_MOTIVATION": {
        "bg_prompt": "dark moody cinematic photography, dramatic shadows, mysterious atmosphere, DSLR 8k",
        "overlay_color": (0, 0, 0, 160),
        "text_color": (255, 255, 255),
        "font_bold": "impact.ttf"
    },
    "CYBERPUNK_NIGHT": {
        "bg_prompt": "cyberpunk city night photography, neon lights, purple and blue tones, wet streets",
        "overlay_color": (20, 0, 40, 140),
        "text_color": (0, 255, 255),
        "font_bold": "arialbd.ttf"
    },
    "MINIMAL_ZEN": {
        "bg_prompt": "clean minimal architecture photography, bright natural light, soft shadows, beige and white textures",
        "overlay_color": (255, 255, 255, 80),
        "text_color": (50, 50, 50),
        "font_bold": "arial.ttf"
    },
    "INDUSTRIAL_BOLD": {
        "bg_prompt": "urban industrial photography, concrete textures, high contrast black and white",
        "overlay_color": (30, 30, 30, 180),
        "text_color": (255, 215, 0), # Dorado
        "font_bold": "impact.ttf"
    }
}

def generar_ilustracion_gemini(prompt: str):
    """Llama a Gemini para generar una imagen de fondo de alto impacto."""
    try:
        print(f"🎨 Generando fondo con Gemini: {prompt[:50]}...")
        # Usamos Imagen 4.0 que es el modelo disponible según el listado
        response = client.models.generate_images(
            model="imagen-4.0-generate-001",
            prompt=prompt,
        )
        from io import BytesIO
        img = Image.open(BytesIO(response.generated_images[0].image.image_bytes))
        return img
    except Exception as e:
        print(f"⚠️ Error Gemini Imagen: {e}. Usando fondo de respaldo estético.")
        return None

def ajustar_texto_multilinea(texto, fuente, ancho_max):
    """Divide el texto en líneas para que quepa en el carrusel."""
    palabras = texto.split()
    lineas = []
    linea_actual = ""
    
    # Crear un objeto Draw temporal para medir texto
    img_temp = Image.new('RGB', (1, 1))
    dibujo = ImageDraw.Draw(img_temp)
    
    for palabra in palabras:
        test_linea = linea_actual + palabra + " "
        w = dibujo.textlength(test_linea, font=fuente)
        if w < ancho_max:
            linea_actual = test_linea
        else:
            lineas.append(linea_actual.strip())
            linea_actual = palabra + " "
    lineas.append(linea_actual.strip())
    return lineas

def generar_imagen_v2(titulo: str, cuerpo: str, indice: int, tema: str, estilo_nombre: str = "DARK_MOTIVATION"):
    """Renderiza una diapositiva premium con capas de impacto."""
    output_dir = "carrusel_generado"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    ancho, alto = 1080, 1350
    estilo = ESTILOS.get(estilo_nombre, ESTILOS["DARK_MOTIVATION"])
    
    # 1. Obtener Fondo de Calidad
    prompt_ia = f"{estilo['bg_prompt']} representing {titulo} and {tema}"
    bg_img = generar_ilustracion_gemini(prompt_ia)
    
    if bg_img is None:
        # Fondo premium degradado (BACKUP)
        bg_img = Image.new('RGB', (ancho, alto), color=(15, 15, 20))
    
    bg_img = ImageOps.fit(bg_img, (ancho, alto))
    
    # 2. Overlay
    overlay = Image.new('RGBA', (ancho, alto), estilo['overlay_color'])
    canvas = bg_img.convert('RGBA')
    canvas = Image.alpha_composite(canvas, overlay)
    
    draw = ImageDraw.Draw(canvas)
    
    # 3. Fuentes
    def get_font(name, size):
        font_paths = [f"C:\\Windows\\Fonts\\{name}", name]
        for path in font_paths:
            try:
                return ImageFont.truetype(path, size)
            except:
                continue
        return ImageFont.load_default()

    font_titulo = get_font(estilo['font_bold'], 115)
    font_cuerpo = get_font("arialbd.ttf", 55)
    font_footer = get_font("arial.ttf", 35)
    
    text_color = estilo['text_color']
    margin = 80
    ancho_util = ancho - (margin * 2)
    
    # 4. Ajustar Texto
    lineas_titulo = ajustar_texto_multilinea(titulo.upper(), font_titulo, ancho_util)
    lineas_cuerpo = ajustar_texto_multilinea(cuerpo, font_cuerpo, ancho_util)

    # 5. Centrar Verticalmente
    alto_linea_titulo = 130
    alto_linea_cuerpo = 75
    separador = 80
    
    alto_total = (len(lineas_titulo) * alto_linea_titulo) + separador + (len(lineas_cuerpo) * alto_linea_cuerpo)
    y_current = (alto - alto_total) / 2
    
    # Dibujar Título con Sombra
    for linea in lineas_titulo:
        w = draw.textlength(linea, font=font_titulo)
        x = (ancho - w) / 2
        draw.text((x+5, y_current+5), linea, font=font_titulo, fill=(0, 0, 0, 200)) # Sombra fuerte
        draw.text((x, y_current), linea, font=font_titulo, fill=text_color)
        y_current += alto_linea_titulo
        
    y_current += (separador - alto_linea_cuerpo)
    
    # Dibujar Cuerpo con Sombra
    for linea in lineas_cuerpo:
        w = draw.textlength(linea, font=font_cuerpo)
        x = (ancho - w) / 2
        draw.text((x+2, y_current+2), linea, font=font_cuerpo, fill=(0, 0, 0, 150))
        draw.text((x, y_current), linea, font=font_cuerpo, fill=text_color)
        y_current += alto_linea_cuerpo
        
    # Footer
    footer_text = f"SLIDE {indice + 1} / 5"
    w_f = draw.textlength(footer_text, font=font_footer)
    draw.text(((ancho - w_f) / 2, alto - 80), footer_text, font=font_footer, fill=(200, 200, 200, 120))
    
    # Guardar
    path = f"{output_dir}/slide_{indice + 1}.png"
    canvas.convert('RGB').save(path, quality=95)
    return path

def crear_imagen_unica(tema: str, contexto: str):
    """Genera una sola imagen de impacto basada en un tema y contexto."""
    print(f"🎨 [Imagen Única] Creando pieza visual para: {tema}")
    
    if not os.path.exists("reels_generados"):
        os.makedirs("reels_generados")
        
    estilo_nombre = random.choice(list(ESTILOS.keys()))
    estilo = ESTILOS[estilo_nombre]
    
    # Pedir a Gemini un prompt artístico para el fondo
    prompt_ia = f"An image that represents the concept of '{tema}' in a {estilo_nombre} style. {estilo['bg_prompt']}"
    fondo = generar_ilustracion_gemini(prompt_ia)
    
    if not fondo:
        fondo = Image.new('RGB', (1080, 1080), (30, 30, 30))
        
    canvas = fondo.resize((1080, 1080))
    canvas = ImageOps.pad(canvas, (1080, 1080), method=Image.Resampling.LANCZOS)
    
    # Overlay sutil
    overlay = Image.new('RGBA', (1080, 1080), estilo['overlay_color'])
    canvas.paste(overlay, (0,0), overlay)
    
    draw = ImageDraw.Draw(canvas)
    
    # Cargar fuentes (reuse logic)
    def get_font(name, size):
        try: return ImageFont.truetype(f"C:\\Windows\\Fonts\\{name}", size)
        except: return ImageFont.load_default()

    font_tit = get_font(estilo['font_bold'], 120)
    
    # Dibujar título centrado
    ancho_util = 1080 - 160
    lineas = ajustar_texto_multilinea(tema.upper(), font_tit, ancho_util)
    
    y_text = (1080 - (len(lineas) * 140)) / 2
    for linea in lineas:
        w = draw.textlength(linea, font=font_tit)
        x = (1080 - w) / 2
        draw.text((x+5, y_text+5), linea, font=font_tit, fill=(0,0,0,180))
        draw.text((x, y_text), linea, font=font_tit, fill=estilo['text_color'])
        y_text += 140
        
    path = f"reels_generados/post_{random.randint(1000,9999)}.png"
    canvas.convert('RGB').save(path, quality=95)
    return path

def generar_carrusel_completo(tema: str, diapositivas: list):
    """Orquestador: Crea las 5 imágenes con un estilo aleatorio."""
    print(f"🖨️  Generando carrusel profesional para: {tema}")
    rutas = []
    estilo_elegido = random.choice(list(ESTILOS.keys()))
    print(f"✨ Estilo visual seleccionado: {estilo_elegido}")
    
    for i, slide in enumerate(diapositivas):
        titulo = slide.get('titulo', 'Sin Título')
        contenido = slide.get('contenido', slide.get('cuerpo', ''))
        p = generar_imagen_v2(titulo, contenido, i, tema, estilo_elegido)
        if p:
            rutas.append(p)
    return rutas
