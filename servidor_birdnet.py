"""Servidor HTTP en Bottle para análisis acústico con BirdNET (BirdWatch).

Este módulo expone un servicio local que recibe grabaciones de audio y las
analiza con el modelo BirdNET para identificar especies de aves.

El paquete birdnet_analyzer 2.4.0 de PyPI ya no incluye el módulo server,
así que este archivo implementa un servicio equivalente con Bottle: recibe
un WAV por multipart/form-data junto con un JSON "meta" y devuelve los
resultados en el mismo formato del servidor original de BirdNET.

    POST /analyze  ->  {"msg": "success", "results": [["Scientific_Common", 0.87], ...]}

Campos aceptados en "meta":
    filename     nombre del archivo recibido
    lat, lon     coordenadas (San Antonio del Tequendama en el cliente)
    week         semana del año (1-48) o -1 para todo el año
    sf_thresh    umbral del filtro por ubicación (por defecto 0.03)
    sensitivity  sensibilidad de detección (por defecto 1.0)
    overlap      traslape entre fragmentos de 3 s (por defecto 0)
    pmode        "avg" (promedio) o "max" para combinar fragmentos
    num_results  cantidad máxima de especies a devolver (10)
    slist        lista de etiquetas BirdNET permitidas; si viene, el análisis
                 SOLO puede devolver esas especies (por ejemplo, el chinigüe)
    save         true para conservar el archivo recibido en --spath

Uso:
    python servidor_birdnet.py [--host 127.0.0.1] [--port 8080] [--spath CARPETA]
"""
import argparse
import json
import os
import tempfile
import time
import uuid

import requests
from bottle import Bottle, request, run

import birdnet_analyzer.config as cfg
from birdnet_analyzer.analyze.utils import iterate_audio_chunks, load_codes
from birdnet_analyzer.species.utils import get_species_list
from birdnet_analyzer.utils import read_lines

aplicacion = Bottle()

# Carpeta para conservar las grabaciones (se llena con --spath).
CARPETA_GUARDADO = ""

EXTENSIONES = (".wav", ".flac", ".mp3", ".ogg", ".m4a", ".wma", ".aiff", ".aif")

# El sitio original del modelo (tuc.cloud) no siempre resuelve. Este espejo
# público de Hugging Face contiene los mismos archivos V2.4 en formato TFLite.
BASE_MODELO = "https://huggingface.co/sammlapp/BirdNET_v2.4/resolve/main/V2.4"
ARCHIVOS_MODELO = {
    "BirdNET_GLOBAL_6K_V2.4_Model_FP32.tflite": f"{BASE_MODELO}/BirdNET_GLOBAL_6K_V2.4_Model_FP32.tflite",
    # El paquete espera el nombre con "V2"; el espejo lo publica sin él.
    "BirdNET_GLOBAL_6K_V2.4_MData_Model_V2_FP16.tflite": f"{BASE_MODELO}/BirdNET_GLOBAL_6K_V2.4_MData_Model_FP16.tflite",
    "BirdNET_GLOBAL_6K_V2.4_Labels.txt": f"{BASE_MODELO}/BirdNET_GLOBAL_6K_V2.4_Labels.txt",
}


# ============================================================
# MODELO: descarga y verificación
# ============================================================


def ensure_modelo_local():
    """Descarga y verifica los archivos del modelo BirdNET en la carpeta local.

    Comprueba si existen los archivos TFLite/etiquetas definidos en
    ``ARCHIVOS_MODELO`` dentro de la carpeta del modelo configurada por
    ``birdnet_analyzer``. Si algún archivo falta o está vacío, lo descarga
    desde el espejo de Hugging Face y lo guarda de forma segura usando un
    archivo temporal ``.part`` antes de moverlo a su destino final.
    """
    carpeta = os.path.dirname(cfg.BIRDNET_MODEL_PATH)
    os.makedirs(carpeta, exist_ok=True)
    for nombre, url in ARCHIVOS_MODELO.items():
        destino = os.path.join(carpeta, nombre)
        if os.path.exists(destino) and os.path.getsize(destino) > 0:
            continue
        print(f"Descargando modelo BirdNET: {nombre}", flush=True)
        respuesta = requests.get(url, stream=True, timeout=120)
        respuesta.raise_for_status()
        temporal = destino + ".part"
        with open(temporal, "wb") as archivo:
            for bloque in respuesta.iter_content(1024 * 1024):
                if bloque:
                    archivo.write(bloque)
        os.replace(temporal, destino)


# ============================================================
# CONFIGURACIÓN DEL ANÁLISIS (según meta recibido)
# ============================================================


def preparar_configuracion(meta):
    """Configura ``birdnet_analyzer`` con los parámetros recibidos en ``meta``.

    Antes de configurar, garantiza que el modelo exista localmente.

    Args:
        meta (dict): Metadatos de análisis enviados por el cliente. Claves
            esperadas (todas opcionales):
            - ``filename`` (str): nombre del archivo original.
            - ``lat`` (float): latitud; -1 desactiva filtro por ubicación.
            - ``lon`` (float): longitud; -1 desactiva filtro por ubicación.
            - ``week`` (int): semana del año (1-48) o -1 para todo el año.
            - ``sf_thresh`` (float): umbral del filtro de especies por ubicación.
            - ``sensitivity`` (float): sensibilidad de la sigmoide.
            - ``overlap`` (float): solapamiento entre fragmentos (0.0 a 2.9).
            - ``pmode`` (str): modo de agregación usado luego en el análisis
              (``avg`` o ``max``).
            - ``num_results`` (int): cantidad máxima de resultados a devolver.
            - ``min_conf`` (float): confianza mínima aceptada.
            - ``slist`` (list[str]): etiquetas BirdNET permitidas; si se envía,
              limita el análisis a esas especies.
            - ``save`` (bool): indica si se debe conservar el audio recibido.
    """
    ensure_modelo_local()

    # Modelo BirdNET V2.4 y sus etiquetas.
    cfg.MODEL_PATH = cfg.BIRDNET_MODEL_PATH
    cfg.LABELS_FILE = cfg.BIRDNET_LABELS_FILE
    cfg.SAMPLE_RATE = cfg.BIRDNET_SAMPLE_RATE
    cfg.SIG_LENGTH = cfg.BIRDNET_SIG_LENGTH
    cfg.LABELS = read_lines(cfg.LABELS_FILE)
    cfg.TRANSLATED_LABELS = cfg.LABELS
    cfg.CODES = load_codes()

    # Parámetros del análisis.
    cfg.CUSTOM_CLASSIFIER = None
    cfg.USE_PERCH = False
    cfg.APPLY_SIGMOID = True
    cfg.SIGMOID_SENSITIVITY = float(meta.get("sensitivity", 1.0))
    cfg.SIG_OVERLAP = min(2.9, max(0.0, float(meta.get("overlap", 0.0))))
    cfg.SIG_MINLEN = 1.0
    cfg.BANDPASS_FMIN = 0
    cfg.BANDPASS_FMAX = 15000
    cfg.AUDIO_SPEED = 1.0
    cfg.BATCH_SIZE = 1
    cfg.CPU_THREADS = 1
    cfg.MIN_CONFIDENCE = float(meta.get("min_conf", 0.01))
    cfg.MERGE_CONSECUTIVE = 1
    cfg.TOP_N = None
    cfg.FILE_SPLITTING_DURATION = 600
    cfg.SKIP_EXISTING_RESULTS = False

    # Ubicación y filtro de especies.
    lat = float(meta.get("lat", -1))
    lon = float(meta.get("lon", -1))
    semana = int(meta.get("week", -1))
    cfg.LATITUDE, cfg.LONGITUDE, cfg.WEEK = lat, lon, semana
    umbral = float(meta.get("sf_thresh", 0.03))
    cfg.LOCATION_FILTER_THRESHOLD = umbral
    cfg.SPECIES_LIST_FILE = None

    # Lista de especies permitidas por el cliente (etiquetas BirdNET
    # "NombreCientifico_NombreComun"). Si viene, tiene prioridad sobre la
    # lista de la ubicación: así la app puede identificar, por ejemplo,
    # solo el chinigüe (copetón).
    permitidas = [
        str(etiqueta).strip()
        for etiqueta in (meta.get("slist") or [])
        if str(etiqueta).strip()
    ]
    if permitidas:
        cfg.SPECIES_LIST = permitidas
    elif lat != -1 and lon != -1:
        cfg.SPECIES_LIST = get_species_list(lat, lon, semana, umbral)
    else:
        cfg.SPECIES_LIST = None


# ============================================================
# ANÁLISIS DEL AUDIO
# ============================================================


def analizar_archivo(ruta, modo):
    """Analiza un archivo de audio y devuelve las especies detectadas.

    Recorre el audio en fragmentos con ``iterate_audio_chunks()``, acumula los
    puntajes por etiqueta y luego consolida una confianza final por especie.

    Args:
        ruta (str): Ruta del archivo de audio a analizar.
        modo (str): Estrategia de agregación de puntajes por fragmento.
            ``"max"`` usa el máximo; cualquier otro valor usa promedio (``avg``).

    Returns:
        list[tuple[str, float]]: Lista de tuplas ``(etiqueta, confianza)``
        ordenadas de mayor a menor confianza, filtradas por ``MIN_CONFIDENCE``
        y por ``SPECIES_LIST`` cuando aplica.
    """
    puntajes = {}
    for _, _, pred in iterate_audio_chunks(ruta):
        for etiqueta, puntaje in zip(cfg.LABELS, pred):
            puntajes.setdefault(etiqueta, []).append(float(puntaje))

    # Filtrar por la lista de especies de la ubicación.
    if cfg.SPECIES_LIST:
        puntajes = {e: p for e, p in puntajes.items() if e in cfg.SPECIES_LIST}

    resultados = []
    for etiqueta, valores in puntajes.items():
        if modo == "max":
            confianza = max(valores)
        else:  # "avg": promedio entre fragmentos
            confianza = sum(valores) / len(valores)
        if confianza >= cfg.MIN_CONFIDENCE:
            resultados.append((etiqueta, round(confianza, 4)))
    resultados.sort(key=lambda par: par[1], reverse=True)
    return resultados


# ============================================================
# ENDPOINTS HTTP
# ============================================================


@aplicacion.get("/")
def raiz():
    """Responde el estado básico del servidor BirdNET.

    Endpoint:
        GET /

    Returns:
        dict: Mensaje de estado y versión del modelo cargado/configurado.
    """
    return {
        "msg": "Servidor BirdNET para BirdWatch activo",
        "modelo": cfg.MODEL_VERSION,
    }


@aplicacion.post("/analyze")
def analizar():
    """Recibe un audio, ejecuta el análisis BirdNET y devuelve predicciones.

    Endpoint:
        POST /analyze

    Form-data esperado:
        - ``audio``: archivo de audio (WAV recomendado).
        - ``meta``: JSON con parámetros de análisis (ver ``preparar_configuracion``).

    Returns:
        dict: Respuesta JSON con ``msg`` y ``results``.
            - Éxito: ``{"msg": "success", "results": [[etiqueta, confianza], ...]}``
            - Error: ``{"msg": "..."}`` con código HTTP 400/500 según el caso.
    """
    subida = request.files.get("audio")
    if subida is None:
        request.response.status = 400
        return {"msg": "No se recibió el campo 'audio'."}

    try:
        meta = json.loads(request.forms.get("meta") or "{}")
    except ValueError:
        meta = {}

    preparar_configuracion(meta)

    limite = max(1, int(meta.get("num_results", 10) or 10))
    modo = str(meta.get("pmode", "avg")).lower()
    guardar = bool(meta.get("save", False))

    # Nombre de archivo seguro y único.
    nombre = os.path.basename(str(meta.get("filename") or "grabacion.wav"))
    if not nombre.lower().endswith(EXTENSIONES):
        nombre += ".wav"
    nombre = f"{uuid.uuid4().hex[:8]}-{nombre}"

    carpeta = CARPETA_GUARDADO if (guardar and CARPETA_GUARDADO) else tempfile.mkdtemp(prefix="birdwatch-")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, nombre)
    subida.save(ruta, overwrite=True)

    try:
        resultados = analizar_archivo(ruta, modo)[:limite]
    except Exception as error:  # noqa: BLE001
        request.response.status = 500
        return {"msg": f"No se pudo analizar el audio: {error}"}
    finally:
        if not (guardar and CARPETA_GUARDADO):
            # Reintento corto para evitar fallos de borrado temporal en Windows.
            for _ in range(5):
                try:
                    os.remove(ruta)
                    break
                except OSError:
                    time.sleep(0.2)

    return {"msg": "success", "results": [list(par) for par in resultados]}


def main():
<<<<<<< HEAD
    """Punto de entrada del servidor HTTP de BirdNET.

    Lee los argumentos de línea de comandos, configura la carpeta opcional de
    guardado de audios y arranca la aplicación Bottle con ``run()``.

    Argumentos CLI soportados:
        --host: dirección de escucha (por defecto ``127.0.0.1``).
        --port: puerto de escucha (por defecto ``8080``).
        --spath: carpeta donde conservar grabaciones recibidas cuando
            ``meta.save`` es verdadero.
    """
=======
    """Lee los argumentos de línea de comandos y arranca el servidor HTTP."""
>>>>>>> f0b3807ad0a37657a0aab7ef8421aefca747c06e
    global CARPETA_GUARDADO

    analizador = argparse.ArgumentParser(description="Servidor BirdNET para BirdWatch")
    analizador.add_argument("--host", default="127.0.0.1")
    analizador.add_argument("--port", type=int, default=8080)
    analizador.add_argument("--spath", default="", help="Carpeta donde conservar las grabaciones recibidas")
    argumentos = analizador.parse_args()

    CARPETA_GUARDADO = argumentos.spath
    if CARPETA_GUARDADO:
        os.makedirs(CARPETA_GUARDADO, exist_ok=True)

    print(f"Servidor BirdNET para BirdWatch en http://{argumentos.host}:{argumentos.port}")
    run(aplicacion, host=argumentos.host, port=argumentos.port, quiet=False)


if __name__ == "__main__":
    main()
