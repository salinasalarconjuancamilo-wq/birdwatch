/* BirdWatch · Carruseles de la portada y de la página de cada parque. */
(function () {
    'use strict';

    var INTERVALO = 6000; // milisegundos entre diapositivas

    // Imagen de reserva si alguna foto aún no se ha descargado.
    var RESERVA = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 427">' +
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">' +
        '<stop offset="0" stop-color="#d8f3dc"/><stop offset="1" stop-color="#52b788"/>' +
        '</linearGradient></defs>' +
        '<rect width="640" height="427" fill="url(#g)"/>' +
        '<text x="320" y="200" font-family="Segoe UI, sans-serif" font-size="28" fill="#1b4332" text-anchor="middle">Foto en camino</text>' +
        '<text x="320" y="236" font-family="Segoe UI, sans-serif" font-size="22" fill="#1b4332" text-anchor="middle">🌿</text>' +
        '</svg>'
    );

    /**
     * Activa un carrusel horizontal con puntos, flechas, teclado y gestos.
     * @param {string} carruselId id del contenedor con las diapositivas.
     * @param {string} puntosId id del contenedor de puntos de navegación.
     * @param {string} anteriorId id del botón «anterior».
     * @param {string} siguienteId id del botón «siguiente».
     * @param {string} etiqueta nombre del contenido para las etiquetas ARIA.
     */
    function iniciarCarrusel(carruselId, puntosId, anteriorId, siguienteId, etiqueta) {
        var carrusel = document.getElementById(carruselId);
        if (!carrusel) return;

        var diapositivas = Array.prototype.slice.call(carrusel.querySelectorAll('.diapositiva'));
        if (diapositivas.length === 0) return;

        var puntos = document.getElementById(puntosId);
        var botonAnterior = document.getElementById(anteriorId);
        var botonSiguiente = document.getElementById(siguienteId);

        var temporizador = null;
        var pausado = false;
        var indiceActual = 0;

        Array.prototype.forEach.call(carrusel.querySelectorAll('img'), function (imagen) {
            imagen.addEventListener('error', function () {
                // Solo se reemplaza una vez para no entrar en un bucle.
                if (imagen.dataset.reserva !== 'si') {
                    imagen.dataset.reserva = 'si';
                    imagen.src = RESERVA;
                }
            });
        });

        /** Crea un punto por diapositiva y lo conecta con ``irA``. */
        function crearPuntos() {
            if (!puntos) return;
            diapositivas.forEach(function (_, i) {
                var punto = document.createElement('button');
                punto.type = 'button';
                punto.setAttribute('role', 'tab');
                punto.setAttribute('aria-label', 'Ver ' + etiqueta + ' ' + (i + 1) + ' de ' + diapositivas.length);
                punto.addEventListener('click', function () {
                    irA(i);
                    reiniciar();
                });
                puntos.appendChild(punto);
            });
        }

        /** Marca como activo el punto de la diapositiva actual. */
        function pintarPuntos() {
            if (!puntos) return;
            Array.prototype.forEach.call(puntos.children, function (punto, i) {
                punto.classList.toggle('activo', i === indiceActual);
                punto.setAttribute('aria-selected', i === indiceActual ? 'true' : 'false');
            });
        }

        /** Calcula qué diapositiva está visible según el desplazamiento. */
        function indiceVisible() {
            var posicion = carrusel.scrollLeft;
            for (var i = 0; i < diapositivas.length; i++) {
                if (diapositivas[i].offsetLeft >= posicion - 8) return i;
            }
            return diapositivas.length - 1;
        }

        /** Desplaza el carrusel a la diapositiva indicada (sin salir del rango). */
        function irA(indice) {
            indice = Math.max(0, Math.min(diapositivas.length - 1, indice));
            indiceActual = indice;
            carrusel.scrollTo({ left: diapositivas[indice].offsetLeft, behavior: 'smooth' });
            pintarPuntos();
        }

        /** Pasa a la siguiente diapositiva, volviendo al inicio al final. */
        function avanzar() {
            irA((indiceActual + 1) % diapositivas.length);
        }

        /** Arranca el avance automático si el carrusel no está pausado. */
        function iniciar() {
            if (pausado || document.hidden) return;
            temporizador = window.setInterval(avanzar, INTERVALO);
        }

        /** Cancela el temporizador del avance automático. */
        function detener() {
            if (temporizador !== null) {
                window.clearInterval(temporizador);
                temporizador = null;
            }
        }

        /** Reinicia la cuenta atrás tras una interacción del usuario. */
        function reiniciar() {
            detener();
            iniciar();
        }

        // Sincroniza los puntos cuando el usuario desliza con el dedo.
        var sincronizando = false;
        carrusel.addEventListener('scroll', function () {
            if (sincronizando) return;
            sincronizando = true;
            window.requestAnimationFrame(function () {
                indiceActual = indiceVisible();
                pintarPuntos();
                sincronizando = false;
            });
        }, { passive: true });

        if (botonAnterior) {
            botonAnterior.addEventListener('click', function () {
                irA(indiceActual - 1);
                reiniciar();
            });
        }
        if (botonSiguiente) {
            botonSiguiente.addEventListener('click', function () {
                irA(indiceActual + 1);
                reiniciar();
            });
        }

        // Teclado: flechas izquierda y derecha.
        carrusel.addEventListener('keydown', function (evento) {
            if (evento.key === 'ArrowLeft') { irA(indiceActual - 1); reiniciar(); }
            if (evento.key === 'ArrowRight') { irA(indiceActual + 1); reiniciar(); }
        });

        // Pausar al interactuar con el carrusel.
        carrusel.addEventListener('mouseenter', function () { pausado = true; detener(); });
        carrusel.addEventListener('mouseleave', function () { pausado = false; iniciar(); });
        carrusel.addEventListener('touchstart', function () { pausado = true; detener(); }, { passive: true });
        carrusel.addEventListener('touchend', function () {
            window.setTimeout(function () { pausado = false; iniciar(); }, 8000);
        });
        document.addEventListener('visibilitychange', function () {
            if (document.hidden) detener();
            else iniciar();
        });

        crearPuntos();
        pintarPuntos();
        iniciar();
    }

    // Portada: aves representativas del municipio.
    iniciarCarrusel('carrusel', 'carrusel-puntos', 'carrusel-anterior', 'carrusel-siguiente', 'ave');
    // Página de un parque: fotos del lugar.
    iniciarCarrusel('carrusel-parque', 'carrusel-parque-puntos', 'carrusel-parque-anterior', 'carrusel-parque-siguiente', 'foto');
})();
