"""
============================================================
 RADAR POLÍTICO — PANTALLA PRINCIPAL
============================================================

Diseño: "Terminal de inteligencia / cable de prensa".
Tipografía: Archivo (titulares) + IBM Plex Sans (texto) + IBM Plex Mono (datos).

Secciones:
  · Barra de indicadores (KPIs)
  · Pestaña MONITOREO: radar con filtros + visor de análisis + laboratorio
  · Pestaña ARCHIVO: historial de todos los análisis generados
  · Exportación de guiones a .txt (para teleprompter)

Para iniciarlo:   streamlit run app.py
(O doble clic en "Abrir Radar Politico.bat" del Escritorio.)

------------------------------------------------------------
 🎨  ¿CAMBIAR COLORES?  Busca el bloque ":root" (PALETA) abajo:
 cambia un hex, guarda y recarga el navegador.
------------------------------------------------------------
"""

from datetime import datetime

import streamlit as st

from backend.cache_db import guardar_analisis, listar_analisis, obtener_analisis
from backend.cerebro_ia import analizar_noticia
from backend.noticias import obtener_noticias

# ============================================================
#  ENFOQUES DEL GUION (desplegable)
# ============================================================
ENFOQUES_UI = {
    "Automático": "auto",
    "Crítico": "critico",
    "Defensa / Refuerzo": "defensa",
    "Educativo / Contexto": "educativo",
}

st.set_page_config(page_title="Radar Político", page_icon="📡", layout="wide")


# ============================================================
#  FUNCIONES DE APOYO (no tocan diseño)
# ============================================================
def partes_bloque(bloque) -> tuple[str, str]:
    """Separa un bloque del guion en (etiqueta, texto), venga como venga.

    La IA a veces entrega texto ("Gancho (0-5s): ...") y otras un objeto
    ({"etiqueta": ..., "texto": ...}). Esta función tolera ambos formatos.
    """
    if isinstance(bloque, dict):
        return str(bloque.get("etiqueta", "")).strip(), str(bloque.get("texto", "")).strip()
    texto_completo = str(bloque)
    if ":" in texto_completo:
        etiqueta, texto = texto_completo.split(":", 1)
        return etiqueta.strip() + ":", texto.strip()
    return "", texto_completo


def bloque_guion_html(bloque) -> str:
    """Convierte un bloque del guion a HTML (etiqueta en oro + texto)."""
    etiqueta, texto = partes_bloque(bloque)
    if etiqueta:
        return f'<span class="tc-lbl">{etiqueta}</span>{texto}'
    return texto


def guion_a_texto(titulo: str, analisis: dict, enfoque_visible: str) -> str:
    """Arma el guion como texto plano para descargar (.txt de teleprompter)."""
    lineas = [
        "RADAR POLÍTICO — GUION PARA VIDEO",
        f"Noticia: {titulo}",
        f"Enfoque: {enfoque_visible}",
        f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        "",
        "ÁNGULO",
        analisis.get("angulo_recomendado", ""),
        "",
        "GUION",
    ]
    for numero, bloque in enumerate(analisis.get("guion_base", []), start=1):
        etiqueta, texto = partes_bloque(bloque)
        lineas.append(f"{numero:02d} · {etiqueta} {texto}".strip())
        lineas.append("")
    lineas += ["LLAMADO A LA ACCIÓN", analisis.get("llamado_a_la_accion", "")]
    return "\n".join(lineas)


# ============================================================
#  ESTILOS — todo el diseño vive aquí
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
.block-container{padding-top:1.3rem; padding-bottom:2.5rem; max-width:1560px;}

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
.headline{font-family:var(--f-disp); font-weight:800; font-size:34px;
  letter-spacing:-.7px; line-height:1.02; margin:12px 0 3px;}
.headline .thin{color:var(--muted); font-weight:600;}
.tagline{font-family:var(--f-mono); font-size:11.5px; letter-spacing:.4px;
  color:var(--muted);}
.rule{height:1px; background:var(--line); margin:14px 0 2px;}

/* ---------- Barra de KPIs ---------- */
.kpis{display:flex; border:1px solid var(--line); border-radius:6px;
  overflow:hidden; margin:12px 0 2px; background:var(--surface);}
.kpi{flex:1; padding:11px 18px; border-right:1px solid var(--line);}
.kpi:last-child{border-right:none;}
.kpi-l{font-family:var(--f-mono); font-size:9.5px; letter-spacing:2px;
  text-transform:uppercase; color:var(--muted); display:block;}
.kpi-v{font-family:var(--f-disp); font-weight:800; font-size:21px;
  color:var(--text); line-height:1.25;}
.kpi-v .u{font-family:var(--f-mono); font-size:10.5px; font-weight:600;
  color:var(--gold); letter-spacing:1px;}

/* ---------- Pestañas ---------- */
.stTabs [data-baseweb="tab-list"]{gap:4px; border-bottom:1px solid var(--line);
  background:transparent;}
.stTabs [data-baseweb="tab"]{font-family:var(--f-mono); font-size:11px;
  letter-spacing:2.2px; text-transform:uppercase; color:var(--muted);
  background:transparent; border-radius:0; padding:6px 16px;}
.stTabs [aria-selected="true"]{color:var(--gold) !important;}
.stTabs [data-baseweb="tab-highlight"]{background-color:var(--gold);}
.stTabs [data-baseweb="tab-border"]{background-color:var(--line);}

/* ---------- Etiquetas de sección ---------- */
.sec{font-family:var(--f-mono); font-size:12px; letter-spacing:2.4px;
  text-transform:uppercase; color:var(--text); display:flex; align-items:center;
  gap:9px; margin:6px 0 12px;}
.sec::before{content:""; width:12px; height:2px; background:var(--gold);}
.sub{font-family:var(--f-mono); font-size:10.5px; letter-spacing:1.8px;
  text-transform:uppercase; color:var(--gold); margin:16px 0 7px;}

/* ---------- Tarjeta de noticia (cable de prensa) ---------- */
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
.stButton > button, .stDownloadButton > button{
  font-family:var(--f-mono); font-size:10.5px; letter-spacing:1.4px;
  text-transform:uppercase; border-radius:4px; border:1px solid var(--line);
  background:transparent; color:var(--muted); padding:3px 12px; width:auto;
  transition:all .14s ease;}
.stButton > button:hover, .stDownloadButton > button:hover{
  border-color:var(--gold); color:var(--gold); background:rgba(201,168,76,.07);}
.stButton > button:focus, .stDownloadButton > button:focus{box-shadow:none; color:var(--gold);}

/* ---------- Controles (inputs / select) ---------- */
div[data-baseweb="select"] > div{background:var(--surface); border-color:var(--line);
  border-radius:4px; font-family:var(--f-mono); font-size:12px;}
.stTextInput input{background:var(--surface); border:1px solid var(--line);
  border-radius:4px; font-family:var(--f-mono); font-size:12.5px; color:var(--text);}
.stTextInput input::placeholder{color:var(--muted);}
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

/* ---------- Archivo ---------- */
.arch-row{display:flex; align-items:baseline; gap:12px; padding:10px 4px;
  border-bottom:1px solid var(--line);}
.arch-date{font-family:var(--f-mono); font-size:10.5px; color:var(--muted); min-width:130px;}
.arch-title{font-family:var(--f-disp); font-weight:700; font-size:15px; color:var(--text);}
[data-testid="stExpander"]{border:1px solid var(--line); border-radius:6px;
  background:var(--surface);}
[data-testid="stExpander"] summary{font-family:var(--f-mono); font-size:12px;
  letter-spacing:.4px;}

/* ---------- Estado vacío ---------- */
.empty{font-family:var(--f-mono); font-size:11.5px; letter-spacing:.6px;
  color:var(--muted); border:1px dashed var(--line); border-radius:6px;
  padding:22px 16px; text-align:center; line-height:1.6;}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar{width:9px; height:9px;}
::-webkit-scrollbar-thumb{background:var(--line); border-radius:8px;}
::-webkit-scrollbar-thumb:hover{background:#2c3445;}

/* ============================================================
   CAPA DE ACABADO — textura, movimiento y micro-interacciones
   ============================================================ */

/* Textura de "scanlines" ultra sutil (identidad de terminal) */
.stApp::before{content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
  background:repeating-linear-gradient(0deg,
    rgba(255,255,255,.012) 0 1px, transparent 1px 3px);}

/* Selección de texto en oro (detalle de marca) */
::selection{background:var(--gold); color:#0B0E14;}

/* Reloj del encabezado */
.clock{font-family:var(--f-mono); font-size:11px; letter-spacing:2px;
  text-transform:uppercase; color:var(--muted); margin-left:18px;}
.clock b{color:var(--text); font-weight:600;}

/* Cinta de titulares (ticker de agencia de noticias) */
.ticker-wrap{overflow:hidden; border:1px solid var(--line); border-left:none;
  border-right:none; background:var(--surface); margin:12px 0 0; white-space:nowrap;
  position:relative;}
.ticker-wrap::before{content:"ÚLTIMA HORA"; position:absolute; left:0; top:0; bottom:0;
  display:flex; align-items:center; padding:0 14px; background:var(--red); color:#fff;
  font-family:var(--f-mono); font-size:9.5px; font-weight:600; letter-spacing:2px;
  z-index:2;}
.ticker{display:inline-block; white-space:nowrap; padding:8px 0 8px 130px;
  font-family:var(--f-mono); font-size:11px; letter-spacing:.4px; color:var(--muted);
  animation:tick 120s linear infinite;}
.ticker:hover{animation-play-state:paused;}
.ticker b{color:var(--gold); font-weight:600;}
.ticker .sep{color:var(--red); padding:0 14px;}
@keyframes tick{0%{transform:translateX(0);}100%{transform:translateX(-50%);}}

/* Entrada escalonada de las tarjetas del radar */
@keyframes rise{from{opacity:0; transform:translateY(7px);}to{opacity:1; transform:none;}}
.wire{animation:rise .38s cubic-bezier(.2,.7,.3,1) both;}
.wire:nth-child(1){animation-delay:.02s;} .wire:nth-child(2){animation-delay:.05s;}
.wire:nth-child(3){animation-delay:.08s;} .wire:nth-child(4){animation-delay:.11s;}
.wire:nth-child(5){animation-delay:.14s;} .wire:nth-child(6){animation-delay:.17s;}
.wire:nth-child(7){animation-delay:.20s;} .wire:nth-child(8){animation-delay:.23s;}

/* Números tabulares en KPIs y horas (alineación perfecta) */
.kpi-v, .time, .tc{font-variant-numeric:tabular-nums;}

/* Botones: leve elevación al pasar el cursor */
.stButton > button:hover, .stDownloadButton > button:hover{transform:translateY(-1px);}
.stButton > button:active, .stDownloadButton > button:active{transform:translateY(0);}

/* Spinner en oro (coherencia hasta en la carga) */
.stSpinner > div{border-top-color:var(--gold) !important;}

/* Los bloques del laboratorio también entran suave */
.angle, .cta{animation:rise .4s ease both;}
.script{animation:rise .4s ease both;}

/* Enlaces con subrayado fino al pasar el cursor */
a:hover{border-bottom:1px solid var(--gold);}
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
#  Encabezado (con reloj en vivo del render)
# ============================================================
DIAS = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
ahora = datetime.now()
reloj = f"{DIAS[ahora.weekday()]} {ahora.day:02d} {MESES[ahora.month - 1]} · <b>{ahora.strftime('%H:%M')}</b>"

st.markdown(
    f"""
    <div class="brand">
        <span class="brand-mark"><b>RADAR</b> · POLÍTICO · COLOMBIA</span>
        <span class="live"><span class="led"></span>En vivo</span>
        <span class="clock">{reloj}</span>
    </div>
    <div class="headline">Radar de Coyuntura <span class="thin">/ Inteligencia editorial</span></div>
    <div class="tagline">Monitoreo de medios colombianos en tiempo real · análisis y guionización estratégica</div>
    <div class="rule"></div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
#  Cinta de titulares (ticker) + Barra de indicadores (KPIs)
# ============================================================
noticias = cargar_noticias()
archivo = listar_analisis()
fuentes_activas = sorted(set(n["fuente"] for n in noticias))
ultima_senal = noticias[0]["fecha"].split("·")[-1].strip() if noticias else "—"

# La cinta muestra los titulares más recientes en movimiento continuo.
# (El contenido va duplicado para que el bucle sea perfecto e infinito.)
if noticias:
    contenido_ticker = "".join(
        f"<b>{n['fuente'].upper()}</b> {n['titulo']}<span class='sep'>◆</span>"
        for n in noticias[:10]
    )
    st.markdown(
        f'<div class="ticker-wrap"><span class="ticker">{contenido_ticker}{contenido_ticker}</span></div>',
        unsafe_allow_html=True,
    )

st.markdown(
    f"""
    <div class="kpis">
        <div class="kpi"><span class="kpi-l">Señales monitoreadas</span>
            <span class="kpi-v">{len(noticias)}</span></div>
        <div class="kpi"><span class="kpi-l">Fuentes activas</span>
            <span class="kpi-v">{len(fuentes_activas)}</span></div>
        <div class="kpi"><span class="kpi-l">Última señal</span>
            <span class="kpi-v"><span class="u">{ultima_senal}</span></span></div>
        <div class="kpi"><span class="kpi-l">Análisis en archivo</span>
            <span class="kpi-v">{len(archivo)}</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
#  Controles: actualizar · búsqueda · categoría · medio · enfoque
# ============================================================
c1, c2, c3, c4, c5 = st.columns([0.9, 1.6, 1.1, 1.2, 1.4])
with c1:
    st.markdown('<div style="height:26px"></div>', unsafe_allow_html=True)
    if st.button("Actualizar"):
        st.cache_data.clear()
        st.rerun()
with c2:
    busqueda = st.text_input("Buscar", placeholder="Palabra clave en titulares…")
with c3:
    filtro_cat = st.selectbox("Categoría", ["Todas", "Política", "Economía", "Social"])
with c4:
    filtro_fuente = st.selectbox("Medio", ["Todos"] + fuentes_activas)
with c5:
    enfoque_visible = st.selectbox(
        "Enfoque del guion",
        list(ENFOQUES_UI.keys()),
        key="enfoque_sel",
        help="Define el ángulo del guion. 'Automático' deja que la IA decida según la noticia.",
    )
enfoque_actual = ENFOQUES_UI[enfoque_visible]

# Aplicamos los filtros a la lista de noticias.
noticias_filtradas = [
    n for n in noticias
    if (filtro_cat == "Todas" or n["categoria"] == filtro_cat)
    and (filtro_fuente == "Todos" or n["fuente"] == filtro_fuente)
    and (not busqueda or busqueda.lower() in n["titulo"].lower())
]

# ============================================================
#  Pestañas: MONITOREO · ARCHIVO
# ============================================================
tab_monitoreo, tab_archivo = st.tabs(["Monitoreo", "Archivo de análisis"])


# ------------------------------------------------------------
#  PESTAÑA 1 · MONITOREO (las tres columnas de trabajo)
# ------------------------------------------------------------
with tab_monitoreo:
    col_radar, col_analisis, col_laboratorio = st.columns([5, 6, 5], gap="large")

    # ---------- IZQUIERDA · RADAR ----------
    with col_radar:
        st.markdown('<div class="sec">Radar de coyuntura</div>', unsafe_allow_html=True)

        if not noticias_filtradas:
            st.markdown(
                '<div class="empty">Sin resultados con esos filtros.<br>'
                "Prueba con otra palabra, categoría o medio.</div>",
                unsafe_allow_html=True,
            )

        # Contenedor con altura fija: el radar tiene su propio scroll.
        radar_scroll = st.container(height=680, border=False)
        with radar_scroll:
            for indice, noticia in enumerate(noticias_filtradas):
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
                '<div class="empty">Selecciona una noticia del radar<br>'
                "y pulsa «Analizar» para ver el análisis aquí.</div>",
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
                st.markdown(
                    f'<div class="body-text">{analisis["contexto_historico"]}</div>',
                    unsafe_allow_html=True,
                )

                st.markdown('<div class="sub">Actores involucrados</div>', unsafe_allow_html=True)
                actores = "".join(
                    f'<div class="actor">{a}</div>' for a in analisis["actores_involucrados"]
                )
                st.markdown(actores, unsafe_allow_html=True)

                st.markdown('<div class="sub">Por qué es importante</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="body-text">{analisis["por_que_importante"]}</div>',
                    unsafe_allow_html=True,
                )

    # ---------- DERECHA · LABORATORIO ----------
    with col_laboratorio:
        st.markdown('<div class="sec">Laboratorio de narrativas</div>', unsafe_allow_html=True)
        analisis = st.session_state.analisis

        if analisis is None:
            st.markdown(
                '<div class="empty">El ángulo, el guion y el llamado<br>'
                "a la acción aparecerán aquí.</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown('<div class="sub">Ángulo recomendado</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="angle">{analisis["angulo_recomendado"]}</div>',
                unsafe_allow_html=True,
            )

            st.markdown('<div class="sub">Guion · listo para grabar</div>', unsafe_allow_html=True)
            for paso, punto in enumerate(analisis["guion_base"], start=1):
                st.markdown(
                    f'<div class="script"><span class="tc">{paso:02d}</span>'
                    f'<div class="script-body">{bloque_guion_html(punto)}</div></div>',
                    unsafe_allow_html=True,
                )

            st.markdown('<div class="sub">Llamado a la acción</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="cta">{analisis["llamado_a_la_accion"]}</div>',
                unsafe_allow_html=True,
            )

            # --- Exportar guion como .txt (para teleprompter) ---
            titulo_actual = (
                st.session_state.noticia_elegida["titulo"]
                if st.session_state.noticia_elegida
                else "Guion"
            )
            st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
            st.download_button(
                "Descargar guion (.txt)",
                data=guion_a_texto(titulo_actual, analisis, enfoque_visible),
                file_name="guion-radar-politico.txt",
                mime="text/plain",
            )


# ------------------------------------------------------------
#  PESTAÑA 2 · ARCHIVO (historial de análisis generados)
# ------------------------------------------------------------
with tab_archivo:
    st.markdown('<div class="sec">Archivo de análisis</div>', unsafe_allow_html=True)

    if not archivo:
        st.markdown(
            '<div class="empty">Todavía no hay análisis guardados.<br>'
            "Cada análisis que generes queda archivado aquí automáticamente.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="meta-line">{len(archivo)} análisis guardados · '
            "los más recientes primero</div>",
            unsafe_allow_html=True,
        )
        for i, registro in enumerate(archivo):
            datos = registro["datos"]
            with st.expander(f"{registro['creado']}  ·  {registro['titulo']}"):
                st.markdown('<div class="sub">Ángulo</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="angle">{datos.get("angulo_recomendado", "")}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown('<div class="sub">Guion</div>', unsafe_allow_html=True)
                for paso, punto in enumerate(datos.get("guion_base", []), start=1):
                    st.markdown(
                        f'<div class="script"><span class="tc">{paso:02d}</span>'
                        f'<div class="script-body">{bloque_guion_html(punto)}</div></div>',
                        unsafe_allow_html=True,
                    )
                st.markdown('<div class="sub">Llamado a la acción</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="cta">{datos.get("llamado_a_la_accion", "")}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
                st.download_button(
                    "Descargar guion (.txt)",
                    data=guion_a_texto(registro["titulo"], datos, "Archivo"),
                    file_name=f"guion-{i + 1}.txt",
                    mime="text/plain",
                    key=f"dl_{i}",
                )
