# Guía de estudio de BirdWatch

Esta guía explica el proyecto **BirdWatch** de forma sencilla y en orden:

1. Qué es el proyecto y cómo se arranca.
2. Qué hace cada carpeta.
3. Qué hace cada archivo.
4. Glosario de palabras que aparecen en el código.

> La versión larga y detallada de la explicación se conserva en `GUIA_DETALLADA.md`.

---

## 1. Qué es BirdWatch

BirdWatch es una aplicación web hecha con **Django (Python)** para el
**Parque Ecológico San Antonio del Tequendama**, en Cundinamarca, Colombia.

Hace cuatro cosas principales:

- **Identifica aves por su canto**: el navegador graba audio, Django lo envía a
  **BirdNET** y se muestran las especies probables con su porcentaje de confianza.
- **Guarda un historial**: cada identificación se guarda en PostgreSQL y se
  consulta desde `/historial/`.
- **Comunidad de avistamientos**: los usuarios registran observaciones con foto,
  lugar, zona y notas; los administradores las aprueban.
- **Contenido informativo**: noticias, ayuda, contacto, código de conducta,
  mapa de parques y carruseles de fotos.

### Cómo se arranca

```powershell
.venv\Scripts\python.exe manage.py preparar     # crea tablas y datos iniciales
.venv\Scripts\python.exe manage.py runserver    # web en http://localhost:3000
```

`runserver` también inicia BirdNET en `http://127.0.0.1:8080`. Si solo se quiere
la web, se usa `--sin-birdnet`.

### Recorrido de una petición

1. El navegador pide una URL.
2. `birdwatch/urls.py` decide qué app la atiende.
3. La vista de esa app consulta modelos, formularios y plantillas.
4. Si es una identificación, `core/views.py` llama a `core/birdnet.py`.
5. `core/birdnet.py` envía el audio a `servidor_birdnet.py`.
6. BirdNET responde y Django guarda la detección y devuelve JSON al navegador.

---

## 2. Qué hace cada carpeta

| Carpeta | Para qué sirve |
|---|---|
| **raíz** | Archivos de arranque, configuración de ejemplo y guías. |
| **`birdwatch/`** | Configuración global del proyecto Django. |
| **`core/`** | Núcleo: usuarios, acceso, identificación con BirdNET y carrusel de aves. |
| **`aves/`** | Catálogo de aves, avistamientos, comentarios, mapa y estadísticas. |
| **`contenido/`** | Noticias, parques, fotos, ayuda, contacto y secciones del sitio. |
| **`plantillas/`** | HTML que Django renderiza para el usuario. |
| **`estaticos/`** | CSS, JavaScript, imágenes y manifiesto de la PWA. |
| **`medios/`** | Fotos subidas por usuarios y administradores (no se versiona). |
| **`estaticos-compilados/`** | Resultado de `collectstatic` (no se versiona). |
| **`.venv/`** | Entorno virtual con las dependencias del proyecto. |

---

## 3. Qué hace cada archivo

### 3.1 Raíz del proyecto

| Archivo | Qué hace |
|---|---|
| `manage.py` | Punto de entrada de los comandos de Django (`runserver`, `migrate`, etc.). |
| `servidor_birdnet.py` | Servidor HTTP propio (Bottle) que analiza audio con BirdNET. |
| `requirements.txt` | Lista de paquetes de Python que necesita el proyecto. |
| `.env.example` | Ejemplo de variables de entorno (base de datos, correo, claves). |
| `README.md` | Instrucciones generales de instalación y uso. |
| `GUIA_PARA_EXPLICAR.md` | Esta guía corta de estudio. |
| `GUIA_DETALLADA.md` | Explicación extensa del proyecto. |

### 3.2 Carpeta `birdwatch/` (configuración)

| Archivo | Qué hace |
|---|---|
| `settings.py` | Configuración central: apps, PostgreSQL, correo, estáticos, zona horaria y seguridad. |
| `urls.py` | Une las rutas de `core`, `aves`, `contenido` y el panel de Django. |
| `context_processors.py` | Inyecta el nombre del parque, la frase y las redes en todas las plantillas. |
| `middleware.py` | Convierte una petición demasiado grande en una respuesta 400 controlada. |
| `errores.py` | Páginas propias para los errores 400, 403, 404 y 500. |
| `asgi.py` | Entrada ASGI para servidores asíncronos. |
| `wsgi.py` | Entrada WSGI para servidores tradicionales. |

### 3.3 Carpeta `core/` (núcleo)

| Archivo | Qué hace |
|---|---|
| `models.py` | Modelos `Deteccion`, `CodigoRecuperacion` y `ControlAcceso`. |
| `views.py` | Portada, login, registro, recuperación de contraseña, identificación, historial y carrusel. |
| `urls.py` | Rutas del núcleo (`/`, `/entrar/`, `/analizar/`, `/carrusel/`, etc.). |
| `forms.py` | Formularios de acceso, cuenta, recuperación y aves del carrusel. |
| `birdnet.py` | Cliente que envía el audio a BirdNET y filtra las respuestas. |
| `permisos.py` | Decoradores `solo_usuario`, `solo_administrador` y `solo_superadmin`. |
| `usuarios.py` | Genera el `username` a partir del nombre y evita nombres reservados. |
| `traducciones.py` | Traduce al español los nombres comunes en inglés de las aves. |
| `admin.py` | Registra detecciones y controles de acceso en el panel de Django. |
| `apps.py` | Configuración de la app `core`. |
| `tests.py` | Pruebas de bloqueo de acceso, cuentas y recuperación de contraseña. |

#### Comandos de `core/management/commands/`

| Archivo | Qué hace |
|---|---|
| `preparar.py` | Aplica migraciones y carga todos los datos iniciales. |
| `sembrar.py` | Crea el superusuario, un usuario de prueba y las aves base. |
| `sembrar_comunidad.py` | (En `aves/`) Carga avistamientos, parques, noticias y preguntas de ejemplo. |
| `runserver.py` | Arranca Django y, si hace falta, el servidor BirdNET. |
| `probar_correo.py` | Envía un correo de prueba para comprobar el SMTP. |
| `configurar_correo.py` | Configura el correo paso a paso y guarda las variables en `.env`. |

### 3.4 Carpeta `aves/` (comunidad y mapa)

| Archivo | Qué hace |
|---|---|
| `models.py` | Modelos `Ave`, `Avistamiento`, `Comentario` y `Validacion`. |
| `views.py` | Listado, creación, edición, detalle, comentarios, validaciones, mapa y estadísticas. |
| `urls.py` | Rutas de avistamientos, mapa y panel de pendientes. |
| `forms.py` | Formulario de avistamiento (con geocerca) y de comentarios. |
| `estadisticas.py` | Calcula los números y destacados que se muestran en el panel. |
| `admin.py` | Administración de aves, avistamientos, comentarios y validaciones. |
| `apps.py` | Configuración de la app `aves`. |
| `tests.py` | Pruebas de los filtros del listado de avistamientos. |
| `management/commands/sembrar_comunidad.py` | Siembra contenido de ejemplo de forma idempotente. |

### 3.5 Carpeta `contenido/` (páginas y panel)

| Archivo | Qué hace |
|---|---|
| `models.py` | Modelos `Noticia`, `PreguntaFrecuente`, `MensajeContacto`, `LugarObservacion`, `FotoParque` y `Seccion`. |
| `views.py` | Páginas públicas de parques, noticias, ayuda, contacto y todo el panel de contenido. |
| `urls.py` | Rutas públicas y rutas de administración del contenido. |
| `forms.py` | Formularios de contacto, parques, fotos, secciones y noticias. |
| `admin.py` | Registra los modelos de contenido en el panel de Django. |
| `apps.py` | Configuración de la app `contenido`. |
| `tests.py` | Pruebas del botón y la acción de eliminar un parque. |

### 3.6 Carpeta `estaticos/js/` (JavaScript)

| Archivo | Qué hace |
|---|---|
| `identificar.js` | Graba el micrófono, construye un WAV mono de 48 kHz, lo envía a `/analizar/` y pinta resultados e historial. |
| `comun.js` | Utilidades comunes: cookies, `fetch` con CSRF, fechas y registro del service worker. |
| `carrusel.js` | Carruseles de la portada y de cada parque (puntos, flechas, teclado y gestos). |
| `mapa.js` | Dibuja el mapa Leaflet con los parques y cambia a OpenStreetMap si Esri falla. |
| `login.js` | Pone el foco en el usuario y permite mostrar u ocultar la contraseña. |
| `sw.js` | Service worker: guarda en caché solo los archivos estáticos de `/estaticos/`. |

### 3.7 Carpeta `estaticos/` (resto)

| Archivo | Qué hace |
|---|---|
| `css/estilos.css` | Estilos generales de todo el sitio. |
| `css/comunidad.css` | Estilos de avistamientos, mapa y estadísticas. |
| `img/logo.png` | Logo del proyecto. |
| `img/aves/*.jpg` | Fotos de las aves del carrusel. |
| `manifest.webmanifest` | Datos para instalar la web como aplicación (PWA). |

### 3.8 Carpeta `plantillas/` (HTML)

| Grupo | Archivos | Para qué sirven |
|---|---|---|
| Base | `base.html` | Estructura común: menú, mensajes y pie de página. |
| Inicio y acceso | `inicio.html`, `login.html`, `registrarse.html`, `cuenta.html`, `recuperar*.html` | Portada y flujo de usuarios. |
| Identificación | `identificar.html` | Interfaz de grabación, resultados e historial. |
| Aves | `aves/*.html` | Listado, formulario, detalle, pendientes, mapa y estadísticas. |
| Contenido | `contenido/*.html` | Noticias, parques, ayuda, contacto y panel de administración. |
| Carrusel | `carrusel_admin.html`, `carrusel_form.html` | Gestión del carrusel de aves. |
| Errores | `400.html`, `403.html`, `404.html`, `500.html` | Páginas de error amigables. |

---

## 4. Glosario de palabras del código

| Palabra | Significado |
|---|---|
| **Django** | Framework de Python con el que está hecha la web. |
| **App** | Módulo de Django con su propio código: `core`, `aves` y `contenido`. |
| **Modelo** | Clase de Python que representa una tabla de la base de datos. |
| **Vista** | Función que recibe una petición y devuelve una página o JSON. |
| **URL / ruta** | Dirección que activa una vista, definida en `urls.py`. |
| **Plantilla** | Archivo HTML que Django rellena con datos. |
| **Formulario** | Clase que valida los datos enviados por el usuario. |
| **Migración** | Archivo que actualiza la estructura de la base de datos. |
| **ORM** | Herramienta de Django para consultar la base con Python en vez de SQL. |
| **QuerySet** | Lista de resultados de una consulta al ORM. |
| **PostgreSQL** | Base de datos relacional que usa el proyecto. |
| **BirdNET** | Modelo de inteligencia artificial que reconoce aves por su canto. |
| **WAV** | Formato de audio sin comprimir que se envía a BirdNET. |
| **PCM 16 bits** | Forma de guardar cada muestra de audio como un número entero. |
| **Mono** | Audio de un solo canal (BirdNET espera mono). |
| **48 kHz** | Frecuencia de muestreo que espera BirdNET. |
| **Remuestrear** | Cambiar la frecuencia de un audio (por ejemplo, de 44.1 a 48 kHz). |
| **RMS** | Medida del volumen de una señal; se usa para el medidor de nivel. |
| **AudioWorklet** | API moderna del navegador para procesar audio. |
| **ScriptProcessor** | API antigua de respaldo para capturar audio. |
| **Multipart/form-data** | Formato HTTP para enviar archivos junto con otros campos. |
| **CSRF** | Protección que impide enviar formularios desde otro sitio. |
| **Token CSRF** | Valor secreto que el navegador debe enviar en cada POST. |
| **JSON** | Formato de texto para intercambiar datos. |
| **Endpoint** | URL que devuelve datos, por ejemplo `/analizar/` o `/historial/`. |
| **Middleware** | Código que se ejecuta antes o después de cada petición. |
| **Context processor** | Función que añade datos a todas las plantillas. |
| **Decorador** | Función que envuelve a otra para añadir una comprobación (por ejemplo, permisos). |
| **Superusuario** | Usuario con todos los permisos (`is_superuser`). |
| **Staff** | Usuario marcado como administrador (`is_staff`). |
| **Sesión** | Datos del usuario que se conservan entre peticiones. |
| **Logout** | Cerrar la sesión. |
| **Hash** | Transformación irreversible de una contraseña para guardarla con seguridad. |
| **SMTP** | Protocolo para enviar correos electrónicos. |
| **Backend de consola** | Modo de correo que imprime los mensajes en la terminal en vez de enviarlos. |
| **Slug** | Texto corto y seguro para una URL, por ejemplo `parque-de-pruebas`. |
| **Query param** | Valor que va después de `?` en una URL (`?zona=Bosque`). |
| **Byte nulo (`\x00`)** | Carácter que PostgreSQL no admite en textos; se descarta al filtrar. |
| **Caché** | Copia temporal de archivos para cargar más rápido. |
| **Service worker** | Script que permite a la web funcionar como aplicación y usar caché. |
| **PWA** | Aplicación web que se puede instalar en el dispositivo. |
| **Leaflet** | Biblioteca de mapas usada en la página del mapa. |
| **Tesela** | Cada cuadro de imagen que compone un mapa. |
| **Idempotente** | Que se puede ejecutar varias veces sin duplicar datos. |
| **Fixture** | Archivo con datos iniciales para cargar en la base. |
| **Comando de gestión** | Comando propio ejecutado con `python manage.py ...`. |
| **`FOREIGN KEY`** | Relación entre dos tablas (por ejemplo, avistamiento → ave). |
| **`related_name`** | Nombre con el que se consulta la relación inversa. |
| **`on_delete`** | Qué ocurre con los hijos cuando se borra el padre. |
| **`Meta`** | Clase interna de un modelo para ordenar, nombrar o restringir. |
| **`__str__`** | Método que decide cómo se muestra un objeto como texto. |
| **`@property`** | Convierte un método en un valor que se lee como atributo. |
| **`@classmethod`** | Método que trabaja con la clase, no con un objeto concreto. |
| **`clean()`** | Método de un formulario que valida varios campos a la vez. |
| **`clean_<campo>`** | Método que valida un campo concreto de un formulario. |
| **`update_fields`** | Lista de columnas que se deben guardar al actualizar. |

---

## 5. Resumen para estudiar

- **`birdwatch/`** configura; **`core/`** autentica e identifica; **`aves/`**
  gestiona la comunidad; **`contenido/`** publica páginas.
- La identificación sigue esta cadena:
  **navegador → `identificar.js` → `core/views.py` → `core/birdnet.py` →
  `servidor_birdnet.py` → BirdNET → PostgreSQL**.
- La seguridad se apoya en **formularios**, **decoradores de permisos**,
  **CSRF**, **bloqueo por intentos fallidos** y **validación de PostgreSQL**.
- Los datos iniciales se crean con **`manage.py preparar`** y los comandos
  **`sembrar`** y **`sembrar_comunidad`**, que son idempotentes.
