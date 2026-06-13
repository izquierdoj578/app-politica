"""
============================================================
 DASHBOARD DE COMUNICACIÓN POLÍTICA  —  PANTALLA PRINCIPAL
============================================================

Diseño: "Terminal de inteligencia / cable de prensa".
Tipografía: Archivo (titulares) + IBM Plex Sans (texto) + IBM Plex Mono (datos).

Para iniciarlo:   streamlit run app.py

------------------------------------------------------------
 🎨  ¿CAMBIAR COLORES?
 - Todos los colores están en el bloque :root (busca "PALETA"
   más abajo). Cambia un hex, guarda y recarga el navegador.
------------------------------------------------------------
"""

import streamlit as st

from backend.cache_db import guardar_analisis, obtener_analisis
from backend.cerebro_ia import analizar_noticia
from backend.noticias import obtener_noticias

# ============================================================
#  ENFOQUES DEL GUION (lo que aparece en el desplegable)
#  Izquierda: texto visible. Derecha: código interno.
# ============================================================
ENFOQUES_UI = {
    "Automático": "auto",
    "Crítico": "critico",
    "Defensa / Refuerzo": "defensa",
    "Educativo / Contexto": "educativo",
}

st.set_page_config(page_title="Radar Político", page_icon="📡", layout="wide")


def bloque_guion_html(bloque) -> str:
    """Convierte un bloque del guion a HTML, sin importar cómo lo devuelva la IA.

    La IA a veces entrega cada bloque como texto ("Gancho (0-5s): ...") y otras
    como objeto ({"etiqueta": "...", "texto": "..."}). Esta función maneja ambos
    y separa la etiqueta (en oro) del texto, para que siempre se vea ordenado.
    """
    if isinstance(bloque, dict):
        etiqueta = str(bloque.get("etiqueta", "")).strip()
        texto = str(bloque.get("texto", "")).strip()
    else:
        texto_completo = str(bloque)
        if ":" in texto_completo:
            etiqueta, texto = texto_completo.split(":", 1)
            etiqueta = etiqueta.strip() + ":"
            texto = texto.strip()
        else:
            etiqueta, texto = "", texto_completo

    if etiqueta:
        return f'<span class="tc-lbl">{etiqueta}</span>{texto}'
    return texto

# ============================================================
#  ESTILOS  —  todo el diseño vive aquí
# ============================================================
ESTILOS_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800&family=IBM+Plex+Mono:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

/* ---------- PALETA (cambia los hex aquí) ---------- */
:root{
  --bg:#0B0E14;          /* fondo tinta            */
  --surface:#11151D;     /* superficies            */
  --surface-2:#161B25;   /* superficie hover       */
  --line:#222834;        /* líneas finas / bordes  */
  --text:#E7E9EE;        /* texto principal        */
  --muted:#828B9A;       /* texto secundario       */
  --gold:#C9A84C;        /* acento oro             */
  --red:#E5484D;         /* en vivo / CTA          */
  --pol:#4C7DD6;         /* categoría Política     */
  --eco:#2FA37A;         /* categoría Economía     */
  --soc:#B978C9;         /* categoría Social       */
  --f-body:'IBM Plex Sans',-apple-system,sans-serif;
  --f-disp:'Archivo','IBM Plex Sans',sans-serif;
  --f-mono:'IBM Plex Mono',ui-monospace,monospace;
}

/* ---------- Limpieza del cromo de Streamlit ---------- */
[data-testid="stHeader"], header, #MainMenu, footer {visibility:hidden; height:0;}
.block-container{padding-top:1.4rem; padding-bottom:2.5rem; max-width:1560px;}

html, body, .stApp, [data-testid="stAppViewContainer"]{
  background:var(--bg); color:var(--text); font-family:var(--f-body);
}
p, span, div, li, label {font-family:var(--f-body);}
a, a:hover {color:var(--gold) !important; text-decoration:none;}
hr {border-color:var(--line);}

/* ---------- Encabezado / marca ---------- */
.brand{display:flex; align-items:center; gap:14px;}
.brand-mark{font-family:var(--f-mono); font-weight:600; font-size:12px;
  letter-spacing:3.5px; text-transform:uppercase; color:var(--muted);}
.brand-mark b{color:var(--text);}
.live{font-family:var(--f-mono); font-size:11px; letter-spacing:2px;
  text-transform:uppercase; color:var(--red); display:inline-flex;
  align-items:center; gap:7px; margin-left:auto;}
.led{width:7px; height:7px; border-radius:50%; background:var(--red);
  box-shadow:0 0 0 0 rgba(229,72,77,.55); animation:led 1.6s infinite;}
@keyframes led{
  0%{box-shadow:0 0 0 0 rgba(229,72,77,.55);}
  70%{box-shadow:0 0 0 7px rgba(229,72,77,0);}
  100%{box-shadow:0 0 0 0 rgba(229,72,77,0);}
}
.headline{font-family:var(--f-disp); font-weight:800; font-size:36px;
  letter-spacing:-.7px; line-height:1.02; margin:12px 0 3px;}
.headline .thin{color:var(--muted); font-weight:600;}
.tagline{font-family:var(--f-mono); font-size:11.5px; letter-spacing:.4px;
  color:var(--muted);}
.rule{height:1px; background:var(--line); margin:16px 0 4px;}

/* ---------- Etiquetas de sección ---------- */
.sec{font-family:var(--f-mono); font-size:12px; letter-spacing:2.4px;
  text-transform:uppercase; color:var(--text); display:flex; align-items:center;
  gap:9px; margin:6px 0 12px;}
.sec::before{content:""; width:12px; height:2px; background:var(--gold);}
.sub{font-family:var(--f-mono); font-size:10.5px; letter-spacing:1.8px;
  text-transform:uppercase; color:var(--gold); margin:16px 0 7px;}

/* ---------- Tarjeta de noticia (estilo cable de prensa) ---------- */
.wire{position:relative; padding:11px 6px 12px; border-bottom:1px solid var(--line);
  transition:background .14s ease;}
.wire:hover{background:var(--surface);}
.wire::before{content:""; position:absolute; left:-6px; top:11px; bottom:12px;
  width:2px; background:transparent; transition:background .14s ease;}
.wire:hover::before{background:var(--gold);}
.wire-top{display:flex; align-items:center; gap:11px; flex-wrap:wrap; margin-bottom:6px;}
.cat{font-family:var(--f-mono); font-size:10px; font-weight:600; letter-spacing:1.3px;
  display:inline-flex; align-items:center; gap:6px;}
.cat::before{content:""; width:7px; height:7px; border-radius:2px;}
.cat-Politica{color:var(--pol);} .cat-Politica::before{background:var(--pol);}
.cat-Economia{color:var(--eco);} .cat-Economia::before{background:var(--eco);}
.cat-Social{color:var(--soc);}  .cat-Social::before{background:var(--soc);}
.src{font-family:var(--f-mono); font-size:10.5px; letter-spacing:.6px;
  text-transform:uppercase; color:var(--text); opacity:.78;}
.time{font-family:var(--f-mono); font-size:10.5px; color:var(--muted); margin-left:auto;}
.wire-title{font-family:var(--f-disp); font-weight:700; font-size:16.5px;
  line-height:1.26; color:var(--text);}

/* ---------- Botones ---------- */
.stButton > button{font-family:var(--f-mono); font-size:10.5px; letter-spacing:1.4px;
  text-transform:uppercase; border-radius:4px; border:1px solid var(--line);
  background:transparent; color:var(--muted); padding:3px 12px; width:auto;
  transition:all .14s ease;}
.stButton > button:hover{border-color:var(--gold); color:var(--gold);
  background:rgba(201,168,76,.07);}
.stButton > button:focus{box-shadow:none; color:var(--gold);}

/* ---------- Selectbox ---------- */
div[data-baseweb="select"] > div{background:var(--surface); border-color:var(--line);
  border-radius:4px; font-family:var(--f-mono); font-size:12px;}
[data-testid="stWidgetLabel"] label{font-family:var(--f-mono); font-size:10.5px;
  letter-spacing:1.5px; text-transform:uppercase; color:var(--muted);}

/* ---------- Visor central ---------- */
.meta-line{font-family:var(--f-mono); font-size:11px; color:var(--muted);
  letter-spacing:.4px; margin-bottom:2px;}
.lead-title{font-family:var(--f-disp); font-weight:700; font-size:19px;
  line-height:1.25; color:var(--text); margin:2px 0 8px;}
.body-text{font-size:14.5px; line-height:1.6; color:var(--text);}
.actor{font-size:13.5px; line-height:1.7; color:var(--text);}
.actor::before{content:"—  "; color:var(--gold);}

/* ---------- Laboratorio (ángulo / guion / CTA) ---------- */
.angle{background:var(--surface); border:1px solid var(--line);
  border-left:2px solid var(--gold); border-radius:4px; padding:13px 15px;
  font-size:14.5px; line-height:1.5; color:var(--text);}
.script{display:flex; gap:13px; padding:11px 2px; border-bottom:1px dashed var(--line);}
.script:last-child{border-bottom:none;}
.tc{font-family:var(--f-mono); font-size:13px; font-weight:600; color:var(--gold);
  min-width:24px;}
.script-body{font-size:14px; line-height:1.55; color:var(--text);}
.tc-lbl{font-family:var(--f-mono); font-size:11.5px; color:var(--gold);
  letter-spacing:.3px; display:block; margin-bottom:3px;}
.cta{background:rgba(229,72,77,.08); border:1px solid rgba(229,72,77,.32);
  border-left:2px solid var(--red); border-radius:4px; padding:13px 15px;
  font-size:14.5px; line-height:1.5; color:var(--text); font-weight:500;}

/* ---------- Estado vacío ---------- */
.empty{font-family:var(--f-mono); font-size:11.5px; letter-spacing:.6px;
  color:var(--muted); border:1px dashed var(--line); border-radius:6px;
  padding:22px 16px; text-align:center; line-height:1.6;}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar{width:9px; height:9px;}
::-webkit-scrollbar-thumb{background:var(--line); border-radius:8px;}
::-webkit-scrollbar-thumb:hover{background:#2c3445;}
</style>
"""
st.markdown(ESTILOS_CSS, unsafe_allow_html=True)


# ============================================================
#  Carga de noticias (caché de 10 minutos)
# ============================================================
@st.cache_data(ttl=600)
def cargar_noticias():
    return obtener_noticias()


# ============================================================
#  Memoria de la sesión
# ============================================================
if "noticia_elegida" not in st.session_state:
    st.session_state.noticia_elegida = None
if "analisis" not in st.session_state:
    st.session_state.analisis = None
if "analisis_key" not in st.session_state:
    st.session_state.analisis_key = None


# ============================================================
#  Encabezado
# ============================================================
st.markdown(
    """
    <div class="brand">
        <span class="brand-mark"><b>RADAR</b> · POLÍTICO · COLOMBIA</span>
        <span class="live"><span class="led"></span>En vivo</span>
    </div>
    <div class="headline">Radar de Coyuntura <span class="thin">/ Inteligencia editorial</span></div>
    <div class="tagline">Monitoreo de medios colombianos en tiempo real · análisis y guionización estratégica</div>
    <div class="rule"></div>
    """,
    unsafe_allow_html=True,
)

# Fila de controles
ctrl_izq, ctrl_med, ctrl_der = st.columns([1, 1, 2])
with ctrl_izq:
    if st.button("Actualizar"):
        st.cache_data.clear()
        st.rerun()
with ctrl_der:
    enfoque_visible = st.selectbox(
        "Enfoque del guion",
        list(ENFOQUES_UI.keys()),
        key="enfoque_sel",
        help="Define el ángulo del guion. 'Automático' deja que la IA decida según la noticia.",
    )
enfoque_actual = ENFOQUES_UI[enfoque_visible]

# ============================================================
#  Tres columnas
# ============================================================
col_radar, col_analisis, col_laboratorio = st.columns([5, 6, 5], gap="large")


# ---------- IZQUIERDA · RADAR ----------
with col_radar:
    st.markdown('<div class="sec">Radar de coyuntura</div>', unsafe_allow_html=True)
    noticias = cargar_noticias()

    if not noticias:
        st.markdown(
            '<div class="empty">Sin noticias por ahora.<br>Revisa tu conexión o backend/fuentes.py.</div>',
            unsafe_allow_html=True,
        )

    for indice, noticia in enumerate(noticias):
        clase_categoria = (
            noticia["categoria"].replace("í", "i").replace("á", "a").replace("ó", "o")
        )
        st.markdown(
            f"""
            <div class="wire">
                <div class="wire-top">
                    <span class="cat cat-{clase_categoria}">{noticia['categoria']}</span>
                    <span class="src">{noticia['fuente']}</span>
                    <span class="time">{noticia['fecha']}</span>
                </div>
                <div class="wire-title">{noticia['titulo']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Analizar →", key=f"btn_{indice}"):
            st.session_state.noticia_elegida = noticia
            st.session_state.analisis = None
            st.rerun()


# ---------- CENTRO · ANÁLISIS ----------
with col_analisis:
    st.markdown('<div class="sec">Visor de análisis</div>', unsafe_allow_html=True)
    noticia = st.session_state.noticia_elegida

    if noticia is None:
        st.markdown(
            '<div class="empty">Selecciona una noticia del radar<br>y pulsa «Analizar» para ver el análisis aquí.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="meta-line">{noticia["fuente"]} · {noticia["fecha"]} · '
            f'<a href="{noticia["enlace"]}" target="_blank">nota original</a></div>'
            f'<div class="lead-title">{noticia["titulo"]}</div>'
            f'<div class="meta-line">Enfoque activo: {enfoque_visible}</div>',
            unsafe_allow_html=True,
        )

        clave_actual = (noticia["titulo"], enfoque_actual)
        if st.session_state.analisis_key != clave_actual:
            st.session_state.analisis = None
            st.session_state.analisis_key = clave_actual

        if st.session_state.analisis is None:
            cacheado = obtener_analisis(noticia["titulo"], enfoque_actual)
            if cacheado:
                st.session_state.analisis = cacheado
                st.toast("Análisis recuperado de la caché.")
            else:
                try:
                    with st.spinner("Analizando la noticia…"):
                        resultado = analizar_noticia(
                            noticia["titulo"], noticia["resumen"], enfoque_actual
                        )
                    guardar_analisis(noticia["titulo"], resultado, enfoque_actual)
                    st.session_state.analisis = resultado
                except Exception as error:
                    st.error(
                        "No se pudo generar el análisis. Revisa tu clave "
                        f"GEMINI_API_KEY e internet.\n\nDetalle técnico: {error}"
                    )

        analisis = st.session_state.analisis
        if analisis:
            st.markdown('<div class="sub">Contexto histórico</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="body-text">{analisis["contexto_historico"]}</div>', unsafe_allow_html=True)

            st.markdown('<div class="sub">Actores involucrados</div>', unsafe_allow_html=True)
            actores = "".join(f'<div class="actor">{a}</div>' for a in analisis["actores_involucrados"])
            st.markdown(actores, unsafe_allow_html=True)

            st.markdown('<div class="sub">Por qué es importante</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="body-text">{analisis["por_que_importante"]}</div>', unsafe_allow_html=True)


# ---------- DERECHA · LABORATORIO ----------
with col_laboratorio:
    st.markdown('<div class="sec">Laboratorio de narrativas</div>', unsafe_allow_html=True)
    analisis = st.session_state.analisis

    if analisis is None:
        st.markdown(
            '<div class="empty">El ángulo, el guion y el llamado<br>a la acción aparecerán aquí.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div class="sub">Ángulo recomendado</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="angle">{analisis["angulo_recomendado"]}</div>', unsafe_allow_html=True)

        st.markdown('<div class="sub">Guion · listo para grabar</div>', unsafe_allow_html=True)
        for paso, punto in enumerate(analisis["guion_base"], start=1):
            st.markdown(
                f'<div class="script"><span class="tc">{paso:02d}</span>'
                f'<div class="script-body">{bloque_guion_html(punto)}</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="sub">Llamado a la acción</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="cta">{analisis["llamado_a_la_accion"]}</div>', unsafe_allow_html=True)
