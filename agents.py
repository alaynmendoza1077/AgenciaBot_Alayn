import os
import json
from groq import Groq
from duckduckgo_search import DDGS
from dotenv import load_dotenv
from google import genai

# Asegurar que las variables de entorno están cargadas
load_dotenv()

def investigar_tema(tema: str) -> str:
    """Busca en internet datos recientes sobre el tema usando DuckDuckGo"""
    print(f"🔍 [Agente Reaserch] Buscando en internet sobre: {tema}")
    try:
        with DDGS() as ddgs:
            # Buscamos los 3 mejores resultados sobre el tema
            resultados = list(ddgs.text(f"{tema} datos sorprendentes e interesantes 2024", max_results=3))
            
            if not resultados:
                return "No se encontró información relevante en internet."
                
            # Extraemos el texto de los resultados para darselo a la IA
            contexto = ""
            for res in resultados:
                contexto += f"- {res['title']}: {res['body']}\n"
                
            print(f"✅ [Agente Research] ¡Información encontrada!")
            return contexto
            
    except Exception as e:
        print(f"❌ Error en la búsqueda: {e}")
        return "Hubo un error al buscar información."


def analizar_texto_profundo(texto_crudo: str) -> str:
    """
    AGENTE NOTEBOOK_LM: Utiliza Gemini 1.5 (con su enorme ventana de contexto) 
    para leer transcripciones completas de videos de YouTube/Blogs y extraer oro puro.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("⚠️ Advertencia: No hay GEMINI_API_KEY. El análisis profundo se omitirá.")
        # Fallback al texto crudo trunco si no hay API
        return texto_crudo[:3000] 
        
    print(f"🧠 [Agente NotebookLM] Analizando documento gigante con Gemini 1.5 ({len(texto_crudo)} caracteres)...")
    
    try:
        client = genai.Client(api_key=api_key)
        
        prompt_analisis = f"""
        Eres un analista de élite estilo 'NotebookLM'. Tu trabajo es encontrar el oro en el ruido.
        A continuación te entregaré la transcripción cruda de un video de YouTube o un artículo completo.
        
        Tu tarea es leerlo TODO y extraer los 5 insights, reflexiones o lecciones más PROFUNDAS e IMPACTANTES.
        Ignora los saludos, los sponsors, la paja y los llamados a suscribirse.
        Ve directo a la carnita, a la psicología profunda, a la sabiduría aplicable. Redacta de forma muy elocuente cada punto.
        
        DOCUMENTO O TRANSCRIPCIÓN DEL USUARIO:
        {texto_crudo}
        """
        response = client.models.generate_content(
            model="gemini-1.5-pro",
            contents=prompt_analisis
        )
        print("✅ [Agente NotebookLM] Análisis profundo completado.")
        return response.text
        
    except Exception as e:
        print(f"❌ Error en NotebookLM: {str(e)}")
        return texto_crudo[:3000]

def generar_presentacion_estudio(tema: str, contexto: str) -> str:
    """
    AGENTE NOTEBOOK_LM (Modo 3): Genera un Mega-Resumen estructurado
    ideal para estudiar, prepararse para un podcast o entender un tema complejo.
    """
    print(f"📚 [Modo Estudio] Preparando Masterclass sobre: {tema}")
    
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        prompt_estudio = f"""
        Actúa como el profesor más brillante de Harvard. Tu tarea es tomar la siguiente información en bruto sobre el tema '{tema}' 
        y transformarla en un 'Cuaderno de Estudio' (estilo NotebookLM) extremadamente estructurado, fácil de digerir y profundo.
        
        Usa emojis estratégicamente, separa los bloques con saltos de línea claros y utiliza negritas para los conceptos importantes.
        
        DEBES incluir ESTRUCTURAMENTE estas 4 secciones:
        1. 🎯 *Resumen Ejecutivo:* (Un párrafo poderoso de 3 líneas que capture la esencia absoluta).
        2. 🧱 *Pilares Fundamentales:* (Los 3 a 5 puntos innegociables del tema, explicados con viñetas y profundidad analítica).
        3. 💡 *Aplicación Práctica:* (¿Cómo usar esta información hoy mismo en la vida real o en un negocio?).
        4. ❓ *Preguntas Frecuentes (FAQ):* (Formula 2 preguntas que alguien tendría sobre esto y respóndelas de forma brillante).
        
        INFORMACIÓN EN BRUTO (Contexto extraído de internet, audios, enlaces o imágenes):
        {contexto}
        """
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt_estudio
        )
        print("✅ [Modo Estudio] Masterclass generada con éxito.")
        return response.text
    except Exception as e:
        print(f"❌ Error generando Masterclass: {str(e)}")
        return "Hubo un error al estructurar el cuaderno de estudio."

import json

def generar_diapositivas(tema: str, contexto: str) -> list:
    """Usa Llama-3 (Groq) para escribir el contenido de un Carrusel de Instagram"""
    print("🧠 [Agente Creador] Escribiendo el contenido de las Diapositivas...")
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "AQUI_PONDREMOS_LA_LLAVE_DE_GROQ":
         raise ValueError("Falta configurar la GROQ_API_KEY en el archivo .env")
         
    client = Groq(api_key=api_key)
    
    prompt = f"""
    Eres un experto creador de contenido viral para Instagram tipo "Notebook/Infografía".
    
    TEMA ELEGIDO POR EL USUARIO: {tema}
    INFORMACIÓN RECIENTE DE INTERNET: 
    {contexto}
    
    Tu tarea es diseñar un Carrusel de 5 diapositivas (slides) muy atractivo y legible.
    
    REGLAS ESTRICTAS:
    1. Debes devolver tu respuesta ÚNICA Y EXCLUSIVAMENTE en formato JSON válido. 
       No incluyas saludos ni texto antes o después del bloque JSON.
    2. El JSON debe ser un arreglo de 5 objetos.
    3. Cada objeto debe tener 2 llaves:
       - "titulo": Un título ganador o gancho corto (Ej: "La regla de los 5 minutos").
       - "cuerpo": Un párrafo muy corto de máximo 2 oraciones (Ej: "Si una tarea toma menos de cinco minutos, hazla al instante. Tu cerebro te lo agradecerá.")
    
    Ejemplo de salida esperada:
    [
      {{"titulo": "El mito de la motivación", "cuerpo": "No esperes a tener ganas para empezar. La motivación llega después de la acción."}},
      ...
    ]
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.4, # Temperatura baja para asegurar que nos de JSON válido
        )
        respuesta_cruda = chat_completion.choices[0].message.content.strip()
        
        # Intentar limpiar la respuesta si Llama-3 añadió "```json" al principio
        if respuesta_cruda.startswith("```json"):
            respuesta_cruda = respuesta_cruda.replace("```json", "").replace("```", "").strip()
        elif respuesta_cruda.startswith("```"):
            respuesta_cruda = respuesta_cruda.replace("```", "").strip()
            
        diapositivas = json.loads(respuesta_cruda)
        print(f"✅ [Agente Creador] ¡{len(diapositivas)} diapositivas generadas con éxito!")
        return diapositivas
        
    except Exception as e:
        print(f"❌ Error al generar las diapositivas: {e}")
        return []

def generar_copy_instagram(tema: str, contexto: str) -> str:
    """Usa Groq para generar una descripción persuasiva y hashtags para Instagram."""
    print("✍️ [Agente Copywriter] Redactando la descripción (Caption) para el post de Instagram...")
    api_key = os.getenv("GROQ_API_KEY")
    client = Groq(api_key=api_key)
    
    prompt = f"""
    Eres un experto Copywriter para redes sociales.
    Hemos creado un carrusel de imágenes muy impactante sobre el tema: {tema}
    Basándote en este contexto reciente: 
    {contexto}
    
    Por favor, escribe el TEXTO DESCRIPTIVO (Copy o Caption) para subir este post a Instagram.
    - Usa un tono persuasivo, motivacional y atrapante.
    - Incluye emojis sutiles pero impactantes.
    - Haz un llamado a la acción (Call to Action) pidiendo que comenten, guarden o compartan.
    - NO uses placeholders tipo [Tu nombre].
    - Al final, incluye 10 hashtags virales relevantes separados por espacio.
    
    DEVUELVE ÚNICAMENTE EL TEXTO FINAL LISTO PARA COPIAR Y PEGAR. No saludes.
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.7,
        )
        print("✅ [Agente Copywriter] ¡Copy y Hashtags listos!")
        return chat_completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"❌ Error al generar el copy: {e}")
        return f"Explora más sobre {tema} en nuestra cuenta. ¡Guarda este post para no olvidarlo! 🚀 #Motivacion #DesarrolloPersonal #Exito"
