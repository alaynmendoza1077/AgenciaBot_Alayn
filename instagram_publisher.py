import os
from instagrapi import Client

def publicar_carrusel(rutas_imagenes: list, caption: str):
    """
    Inicia sesión en Instagram y sube una lista de rutas de imágenes 
    como un carrusel (álbum) con el pie de foto dado.
    """
    print("🚀 [Instagram Publisher] Conectando con los servidores de Instagram...")
    
    username = os.getenv("IG_USERNAME")
    password = os.getenv("IG_PASSWORD")
    
    if not username or not password or username == "TU_USUARIO_AQUI":
         print("❌ Error: Faltan las credenciales 'IG_USERNAME' y 'IG_PASSWORD' en el archivo .env")
         print("El carrusel se guardó localmente, pero NO se publicó.")
         return False
         
    cl = Client()
    # Para evitar bloqueos por logins constantes, guardamos la sesión
    session_file = "ig_session.json"
    
    try:
        # Intentar cargar sesión anterior si existe
        if os.path.exists(session_file):
            print("🔄 Cargando sesión guardada para evitar alertas de seguridad...")
            cl.load_settings(session_file)
            # Volvemos a llamar a login. Instagrapi reutilizará las cookies si son válidas;
            # si están vencidas, hará un login fresco automáticamente.
            cl.login(username, password)
        else:
            print("🔑 Realizando primer login en Instagram (esto puede tardar unos segundos)...")
            cl.login(username, password)
            cl.dump_settings(session_file)
            print("✅ Sesión guardada de forma segura en disco.")
            
        print(f"✅ ¡Login Exitoso como @{username}! Empaquetando {len(rutas_imagenes)} imágenes...")
        
        # Subir el carrusel (album_upload)
        media = cl.album_upload(
            paths=rutas_imagenes,
            caption=caption
        )
        
        print(f"🌟 ¡MAGIA PURA! El Carrusel ha sido publicado en Instagram exitosamente.")
        print(f"🔗 Puedes verlo aquí: https://www.instagram.com/p/{media.code}/")
        return True
        
    except Exception as e:
        error_msg = str(e).lower()
        if "challenge" in error_msg or "twofactor" in error_msg or "two-factor" in error_msg or "login_required" in error_msg:
            print("\n" + "="*50)
            print("🚨 ⚠️ ATENCIÓN REQUERIDA POR INSTAGRAM ⚠️ 🚨")
            print("="*50)
            print("Instagram ha detectado un inicio de sesión desde un nuevo dispositivo (Este Bot).")
            print("Puede que te haya enviado un CÓDIGO DE 6 DÍGITOS por SMS, WhatsApp o Correo, o requiera que abras la app en tu celular y presiones 'Fui Yo'.")
            print("="*50)
            codigo = input("👉 Escribe el código de seguridad de 6 dígitos aquí (o solo presiona ENTER si ya aprobaste en tu celular): ")
            
            try:
                if codigo.strip():
                    print("Enviando código a Instagram...")
                    # Si instagrapi nos pidiera challenge resolver, esto lo haría (requiere métodos extra que no siempre corren en plano). 
                    # Lo recomendado a nivel programación limpia si falla login.login() es volver a hacerlo.
                    cl.login(username, password, verification_code=codigo.strip())
                else:
                    cl.login(username, password)
                    
                cl.dump_settings(session_file)
                print("✅ ¡Bloqueo de seguridad superado y sesión guardada!")
                print(f"Empaquetando {len(rutas_imagenes)} imágenes...")
                
                media = cl.album_upload(paths=rutas_imagenes, caption=caption)
                print(f"🌟 ¡MAGIA PURA! El Carrusel ha sido publicado en IG.")
                print(f"🔗 Míralo aquí: https://www.instagram.com/p/{media.code}/")
                return True
            except Exception as e2:
                print(f"❌ Error secundario de verificación: {e2}")
                print("Por favor, entra a la app de Instagram, ve a Notificaciones o Configuración y acepta el inicio de sesión. Luego vuelve a iniciar este bot.")
                return False
        else:
            print(f"❌ Error CRÍTICO publicando en Instagram: {e}")
            return False
