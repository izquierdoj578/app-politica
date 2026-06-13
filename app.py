"""
============================================================
 DASHBOARD DE COMUNICACIÓN POLÍTICA  —  PANTALLA PRINCIPAL
============================================================

Este es el archivo que dibuja TODO lo que ves en pantalla.
Está dividido en 3 columnas:

   ┌───────────────┬───────────────────┬────────────────┐
   │ RADAR DE      │ VISOR DE ANÁLISIS │ LABORATORIO DE │
   │ COYUNTURA     │ ESTRATÉGICO       │ NARRATIVAS     │
   │ (noticias)    │ (contexto IA)     │ (guiones/CTA)  │
   └───────────────┴───────────────────┴────────────────┘

Para iniciarlo escribe en la terminal:   streamlit run app.py

------------------------------------------------------------
 🎨  ¿QUIERES CAMBIAR COLORES, FUENTES O TAMAÑOS?
 - Colores/fuente general:  edita el archivo .streamlit/config.toml
 - Detalles visuales finos: edita la sección "ESTILOS" más abajo
   (busca el bloque ESTILOS_CSS). Cada línea está comentada.
------------------------------------------------------------
"""

import streamlit as st

from backend.cache_db import guardar_analisis, obtener_analisis
from backend.cerebro_ia import analizar_noticia
from backend.noticias import obtener_noticias

# ============================================================
#  1. CONFIGURACIÓN GENERAL DE LA PÁGINA
#     (título de la pestaña del navegador y diseño ancho)
# ============================================================
st.set_page_config(
    page_title="Radar Político",   # ← Texto en la pestaña del navegador
    page_icon="📡",                 # ← Ícono (puedes poner cualquier emoji)
    layout="wide",                  # "wide" usa toda la pantalla; "centered" la centra
)

# ============================================================
#  2. ESTILOS (COLORES Y TIPOGRAFÍA)
#     👇 CAMBIA AQUÍ LOS COLORES SIN TOCAR LA LÓGICA 👇
#     Usa códigos de color hexadecimales (ej. "#1f6feb").
# ============================================================
COLOR_POLITICA = "#1f6feb"   # Etiqueta azul para noticias de Política
COLOR_ECONOMIA = "#2da44e"   # Etiqueta verde para Economía
COLOR_SOCIAL = "#bf8700"     # Etiqueta ámbar para Social
COLOR_TITULO = "#0d1117"     # Color del texto de los titulares
TAMANO_TITULAR = "16px"      # Tamaño de letra de los titulares en el radar

ESTILOS_CSS = f"""
<style>
    /* Tarjeta de cada noticia en el radar */
    .tarjeta-noticia {{
        border: 1px solid #d0d7de;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        background-color: #ffffff;
    }}
    .titular {{
        font-size: {TAMANO_TITULAR};
        font-weight: 600;
        color: {COLOR_TITULO};
        margin-bottom: 4px;
    }}
    .meta {{ font-size: 12px; color: #57606a; }}
    /* Etiquetas de categoría con color */
    .etiqueta {{
        display: inline-block; padding: 2px 8px; border-radius: 12px;
        color: white; font-size: 11px; font-weight: 600; margin-right: 6px;
    }}
    .Politica {{ background-color: {COLOR_POLITICA}; }}
    .Economia {{ background-color: {COLOR_ECONOMIA}; }}
    .Social   {{ background-color: {COLOR_SOCIAL}; }}
</style>
"""
st.markdown(ESTILOS_CSS, unsafe_allow_html=True)


# ============================================================
#  3. CARGA DE NOTICIAS (con memoria temporal de 10 minutos)
#     @st.cache_data evita volver a descargar los RSS en cada
#     clic; se refresca solo cada 10 minutos (600 segundos).
# ============================================================
@st.cache_data(ttl=600)
def cargar_noticias():
    return obtener_noticias()


# ============================================================
#  4. MEMORIA DE LA SESIÓN
#     Guarda qué noticia eligió el usuario para mostrar su
#     análisis en las columnas del centro y la derecha.
# ============================================================
if "noticia_elegida" not in st.session_state:
    st.session_state.noticia_elegida = None
if "analisis" not in st.session_state:
    st.session_state.analisis = None


# ============================================================
#  5. ENCABEZADO
# ============================================================
st.title("📡 Radar de Coyuntura Política")
st.caption("Noticias de Colombia en tiempo real, analizadas para tu estrategia de contenido.")

# Botón para forzar la actualización de noticias
if st.button("🔄 Actualizar noticias"):
    st.cache_data.clear()
    st.rerun()

# ============================================================
#  6. LAS TRES COLUMNAS DEL DASHBOARD
#     Los números [5, 6, 5] controlan el ANCHO relativo de cada
#     columna. Cámbialos para hacer una más ancha o más angosta.
# ============================================================
col_radar, col_analisis, col_laboratorio = st.columns([5, 6, 5])


# ------------------------------------------------------------
#  COLUMNA IZQUIERDA · RADAR DE COYUNTURA (lista de noticias)
# ------------------------------------------------------------
with col_radar:
    st.subheader("🗞️ Radar de Coyuntura")
    noticias = cargar_noticias()

    if not noticias:
        st.warning(
            "No se pudieron cargar noticias en este momento. "
            "Revisa tu conexión o las fuentes en backend/fuentes.py."
        )

    for indice, noticia in enumerate(noticias):
        # Quitamos acentos de la categoría para usarla como clase CSS.
        clase_categoria = (
            noticia["categoria"]
            .replace("í", "i").replace("á", "a").replace("ó", "o")
        )
        st.markdown(
            f"""
            <div class="tarjeta-noticia">
                <span class="etiqueta {clase_categoria}">{noticia['categoria']}</span>
                <span class="meta">{noticia['fuente']} · {noticia['fecha']}</span>
                <div class="titular">{noticia['titulo']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        # Botón para analizar esta noticia concreta.
        if st.button("🔍 Analizar", key=f"btn_{indice}"):
            st.session_state.noticia_elegida = noticia
            st.session_state.analisis = None  # se recalcula abajo
            st.rerun()


# ------------------------------------------------------------
#  COLUMNA CENTRAL · VISOR DE ANÁLISIS ESTRATÉGICO
# ------------------------------------------------------------
with col_analisis:
    st.subheader("🧠 Visor de Análisis Estratégico")
    noticia = st.session_state.noticia_elegida

    if noticia is None:
        st.info("👈 Elige una noticia en el Radar y pulsa «Analizar» para ver el análisis aquí.")
    else:
        st.markdown(f"**Noticia analizada:** {noticia['titulo']}")
        st.markdown(f"[Leer la nota original]({noticia['enlace']})")
        st.divider()

        # Si todavía no tenemos el análisis, lo buscamos en caché o lo pedimos a la IA.
        if st.session_state.analisis is None:
            # 1º intentamos la caché (gratis, instantáneo).
            cacheado = obtener_analisis(noticia["titulo"])
            if cacheado:
                st.session_state.analisis = cacheado
                st.toast("Análisis recuperado de la caché (sin gastar tokens).")
            else:
                # 2º si no está, llamamos a la IA y guardamos el resultado.
                try:
                    with st.spinner("La IA está analizando la noticia…"):
                        resultado = analizar_noticia(noticia["titulo"], noticia["resumen"])
                    guardar_analisis(noticia["titulo"], resultado)
                    st.session_state.analisis = resultado
                except Exception as error:
                    st.error(
                        "No se pudo generar el análisis. Revisa que tu clave "
                        "ANTHROPIC_API_KEY esté configurada y tengas internet.\n\n"
                        f"Detalle técnico: {error}"
                    )

        # Mostramos el análisis (si ya existe).
        analisis = st.session_state.analisis
        if analisis:
            st.markdown("#### 📚 Contexto histórico")
            st.write(analisis["contexto_historico"])

            st.markdown("#### 👥 Actores involucrados")
            for actor in analisis["actores_involucrados"]:
                st.markdown(f"- {actor}")

            st.markdown("#### ⭐ ¿Por qué es importante?")
            st.write(analisis["por_que_importante"])


# ------------------------------------------------------------
#  COLUMNA DERECHA · LABORATORIO DE NARRATIVAS
# ------------------------------------------------------------
with col_laboratorio:
    st.subheader("🎬 Laboratorio de Narrativas")
    analisis = st.session_state.analisis

    if analisis is None:
        st.info("Aquí aparecerán el ángulo, el guion y el llamado a la acción.")
    else:
        st.markdown("#### 🎯 Ángulo recomendado")
        st.success(analisis["angulo_recomendado"])

        st.markdown("#### 📝 Guion base / Hilo conductor")
        for paso, punto in enumerate(analisis["guion_base"], start=1):
            st.markdown(f"**{paso}.** {punto}")

        st.markdown("#### 📣 Llamado a la acción (CTA)")
        st.warning(analisis["llamado_a_la_accion"])
