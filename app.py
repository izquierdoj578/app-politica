"""
============================================================
 EL RADAR POLÍTICO — PANTALLA PRINCIPAL
============================================================

Dirección de diseño: "Boletín de inteligencia nocturno".
ADN de periódico (cabecera serif, dobles filetes, folios,
sello editorial, dial de radar animado) sobre tinta cálida
con rojo editorial.

Tipografías:
  · Fraunces        → titulares y cabecera (serif con carácter)
  · Libre Franklin  → texto corrido (la sans de la prensa)
  · Spline Sans Mono→ datos, horas, etiquetas

Secciones:
  · Cabecera de diario + sello "USO ESTRATÉGICO" + dial radar
  · Cinta ÚLTIMA HORA + franja de indicadores
  · MONITOREO: radar filtrable + visor (con urgencia/vigencia)
    + laboratorio (guion, CTA y COPY para redes con botón copiar)
  · ARCHIVO: historial de análisis + exportación .txt

Para iniciarlo:   streamlit run app.py
(O doble clic en "Abrir Radar Politico.bat" del Escritorio.)

------------------------------------------------------------
 🎨  ¿CAMBIAR COLORES?  Busca el bloque ":root" (PALETA):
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

st.set_page_config(page_title="El Radar Político", page_icon="📡", layout="wide")


# ============================================================
#  FUNCIONES DE APOYO (no tocan diseño)
# ============================================================
def partes_bloque(bloque) -> tuple[str, str]:
    """Separa un bloque del guion en (etiqueta, texto), venga como venga."""
    if isinstance(bloque, dict):
        return str(bloque.get("etiqueta", "")).strip(), str(bloque.get("texto", "")).strip()
    texto_completo = str(bloque)
    if ":" in texto_completo:
        etiqueta, texto = texto_completo.split(":", 1)
        return etiqueta.strip() + ":", texto.strip()
    return "", texto_completo


def bloque_guion_html(bloque) -> str:
    """Convierte un bloque del guion a HTML (etiqueta en rojo + texto)."""
    etiqueta, texto = partes_bloque(bloque)
    if etiqueta:
        return f'<span class="tc-lbl">{etiqueta}</span>{texto}'
    return texto


def guion_a_texto(titulo: str, analisis: dict, enfoque_visible: str) -> str:
    """Arma el paquete completo como texto plano para descargar (.txt)."""
    lineas = [
        "EL RADAR POLÍTICO — PAQUETE DE CONTENIDO",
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
    lineas += ["LLAMADO A LA ACCIÓN", analisis.get("llamado_a_la_accion", ""), ""]

    # Copy para redes (si el análisis lo trae).
    copys = analisis.get("copys") or {}
    if copys:
        lineas.append("COPY PARA REDES")
        for i, t in enumerate(copys.get("titulos_video", []), start=1):
            lineas.append(f"Título {i}: {t}")
        if copys.get("caption"):
            lineas += ["", "Caption:", copys["caption"]]
        if copys.get("hashtags"):
            lineas += ["", "Hashtags:", " ".join(copys["hashtags"])]
    return "\n".join(lineas)


# ============================================================
#  ESTILOS — todo el diseño vive aquí
# ============================================================
ESTILOS_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;0,9..144,900;1,9..144,600;1,9..144,900&family=Libre+Franklin:wght@400;500;600&family=Spline+Sans+Mono:wght@500;600&display=swap');

/* ---------- PALETA (cambia los hex aquí) ---------- */
:root{
  --ink:#0F0C08;         /* fondo: tinta cálida        */
  --paper-d:#171310;     /* superficie                  */
  --paper-d2:#1D1813;    /* superficie elevada          */
  --line:#2C251C;        /* filetes / bordes            */
  --cream:#EFE7D8;       /* texto: crema de papel       */
  --cream-dim:#A79A85;   /* texto secundario            */
  --red:#D8402F;         /* rojo editorial (marca)      */
  --red-soft:rgba(216,64,47,.14);
  --pol:#6E93E8;         /* categoría Política          */
  --eco:#4CAE8A;         /* categoría Economía          */
  --soc:#C583B8;         /* categoría Social            */
  --f-disp:'Fraunces',Georgia,serif;
  --f-body:'Libre Franklin',-apple-system,sans-serif;
  --f-mono:'Spline Sans Mono',ui-monospace,monospace;
}

/* ---------- Limpieza del cromo de Streamlit ---------- */
[data-testid="stHeader"], header, #MainMenu, footer {visibility:hidden; height:0;}
.block-container{padding-top:1.2rem; padding-bottom:2.5rem; max-width:1560px;}

html, body, .stApp, [data-testid="stAppViewContainer"]{
  background:radial-gradient(1400px 700px at 50% -20%, #1A1510 0%, var(--ink) 55%);
  color:var(--cream); font-family:var(--f-body);
}
p, span, div, li, label {font-family:var(--f-body);}
a, a:hover {color:var(--red) !important; text-decoration:none;}
a:hover{border-bottom:1px solid var(--red);}
hr {border-color:var(--line);}
::selection{background:var(--red); color:var(--cream);}

/* Grano de papel (textura sutil sobre todo) */
.stApp::after{content:""; position:fixed; inset:0; pointer-events:none; z-index:0;
  opacity:.5; background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)' opacity='0.045'/%3E%3C/svg%3E");}

/* ---------- CABECERA DE DIARIO ---------- */
.mast{display:flex; align-items:center; gap:20px; padding:4px 0 2px;}
.dial{position:relative; width:52px; height:52px; border:1px solid var(--line);
  border-radius:50%; background:var(--paper-d); flex:none; overflow:hidden;}
.dial::before{content:""; position:absolute; inset:8px; border:1px dashed var(--line);
  border-radius:50%;}
.dial-sweep{position:absolute; inset:0; border-radius:50%;
  background:conic-gradient(from 0deg, rgba(216,64,47,.55), transparent 70deg);
  animation:sweep 3.5s linear infinite;}
.dial-dot{position:absolute; left:50%; top:50%; width:5px; height:5px; margin:-2.5px;
  border-radius:50%; background:var(--red); z-index:2;}
@keyframes sweep{to{transform:rotate(360deg);}}

.mast-kicker{font-family:var(--f-mono); font-size:10px; letter-spacing:3px;
  text-transform:uppercase; color:var(--cream-dim);}
.mast-kicker b{color:var(--red); font-weight:600;}
.mast-name{font-family:var(--f-disp); font-weight:900; font-size:46px;
  letter-spacing:-1px; line-height:1; color:var(--cream); margin:4px 0 5px;}
.mast-name em{font-style:italic; color:var(--red);}
.mast-sub{font-family:var(--f-mono); font-size:10.5px; letter-spacing:.6px;
  color:var(--cream-dim);}

.mast-right{margin-left:auto; display:flex; align-items:center; gap:22px;}
.stamp{border:2px solid var(--red); color:var(--red); transform:rotate(-5deg);
  font-family:var(--f-mono); font-size:9px; font-weight:600; letter-spacing:2.2px;
  text-transform:uppercase; text-align:center; padding:7px 11px; border-radius:2px;
  opacity:.92; animation:stamp .5s cubic-bezier(.2,1.4,.4,1) both .3s; line-height:1.7;}
@keyframes stamp{from{opacity:0; transform:rotate(-5deg) scale(1.6);}
  to{opacity:.92; transform:rotate(-5deg) scale(1);}}
.mast-meta{text-align:right;}
.clock{font-family:var(--f-mono); font-size:11px; letter-spacing:1.8px;
  text-transform:uppercase; color:var(--cream-dim); display:block;}
.clock b{color:var(--cream); font-weight:600;}
.live{font-family:var(--f-mono); font-size:10px; letter-spacing:2px;
  text-transform:uppercase; color:var(--red); display:inline-flex;
  align-items:center; gap:7px; margin-top:5px;}
.led{width:7px; height:7px; border-radius:50%; background:var(--red);
  box-shadow:0 0 0 0 rgba(216,64,47,.55); animation:led 1.6s infinite;}
@keyframes led{0%{box-shadow:0 0 0 0 rgba(216,64,47,.55);}
  70%{box-shadow:0 0 0 7px rgba(216,64,47,0);}
  100%{box-shadow:0 0 0 0 rgba(216,64,47,0);}}

/* Doble filete de periódico */
.rule-thick{height:3px; background:var(--cream); opacity:.85; margin-top:12px;}
.rule-thin{height:1px; background:var(--line); margin-top:3px;}

/* ---------- CINTA ÚLTIMA HORA ---------- */
.ticker-wrap{overflow:hidden; border-bottom:1px solid var(--line);
  background:var(--paper-d); margin:0; white-space:nowrap; position:relative;}
.ticker-wrap::before{content:"ÚLTIMA HORA"; position:absolute; left:0; top:0; bottom:0;
  display:flex; align-items:center; padding:0 14px; background:var(--red); color:var(--cream);
  font-family:var(--f-mono); font-size:9.5px; font-weight:600; letter-spacing:2px; z-index:2;}
.ticker{display:inline-block; white-space:nowrap; padding:8px 0 8px 130px;
  font-family:var(--f-mono); font-size:11px; letter-spacing:.4px; color:var(--cream-dim);
  animation:tick 120s linear infinite;}
.ticker:hover{animation-play-state:paused;}
.ticker b{color:var(--cream); font-weight:600;}
.ticker .sep{color:var(--red); padding:0 14px;}
@keyframes tick{0%{transform:translateX(0);}100%{transform:translateX(-50%);}}

/* ---------- FRANJA DE INDICADORES ---------- */
.kpis{display:flex; border-bottom:1px solid var(--line); margin:0 0 4px;}
.kpi{flex:1; padding:12px 18px 11px; border-right:1px solid var(--line);}
.kpi:first-child{padding-left:4px;}
.kpi:last-child{border-right:none;}
.kpi-l{font-family:var(--f-mono); font-size:9px; letter-spacing:2.2px;
  text-transform:uppercase; color:var(--cream-dim); display:block; margin-bottom:2px;}
.kpi-v{font-family:var(--f-disp); font-weight:900; font-size:23px;
  color:var(--cream); line-height:1.15; font-variant-numeric:tabular-nums;}
.kpi-v .u{font-family:var(--f-mono); font-size:11px; font-weight:600;
  color:var(--red); letter-spacing:1px;}

/* ---------- Pestañas ---------- */
.stTabs [data-baseweb="tab-list"]{gap:4px; border-bottom:1px solid var(--line);}
.stTabs [data-baseweb="tab"]{font-family:var(--f-mono); font-size:11px;
  letter-spacing:2.2px; text-transform:uppercase; color:var(--cream-dim);
  background:transparent; border-radius:0; padding:6px 16px;}
.stTabs [aria-selected="true"]{color:var(--red) !important;}
.stTabs [data-baseweb="tab-highlight"]{background-color:var(--red);}
.stTabs [data-baseweb="tab-border"]{background-color:var(--line);}

/* ---------- Etiquetas de sección (con folio) ---------- */
.sec{font-family:var(--f-mono); font-size:11.5px; letter-spacing:2.6px;
  text-transform:uppercase; color:var(--cream); display:flex; align-items:baseline;
  gap:10px; margin:8px 0 12px; border-bottom:1px solid var(--line); padding-bottom:8px;}
.folio{color:var(--red); font-weight:600;}
.sub{font-family:var(--f-mono); font-size:10px; letter-spacing:2px;
  text-transform:uppercase; color:var(--red); margin:17px 0 7px;}

/* ---------- Cable de prensa (tarjeta de noticia) ---------- */
@keyframes rise{from{opacity:0; transform:translateY(7px);}to{opacity:1; transform:none;}}
.wire{position:relative; padding:11px 6px 12px; border-bottom:1px solid var(--line);
  transition:background .14s ease; animation:rise .38s cubic-bezier(.2,.7,.3,1) both;}
.wire:nth-child(1){animation-delay:.02s;} .wire:nth-child(2){animation-delay:.05s;}
.wire:nth-child(3){animation-delay:.08s;} .wire:nth-child(4){animation-delay:.11s;}
.wire:nth-child(5){animation-delay:.14s;} .wire:nth-child(6){animation-delay:.17s;}
.wire:nth-child(7){animation-delay:.20s;} .wire:nth-child(8){animation-delay:.23s;}
.wire:hover{background:var(--paper-d);}
.wire::before{content:""; position:absolute; left:-6px; top:11px; bottom:12px;
  width:2px; background:transparent; transition:background .14s ease;}
.wire:hover::before{background:var(--red);}
.wire-top{display:flex; align-items:center; gap:11px; flex-wrap:wrap; margin-bottom:6px;}
.cat{font-family:var(--f-mono); font-size:9.5px; font-weight:600; letter-spacing:1.4px;
  text-transform:uppercase; display:inline-flex; align-items:center; gap:6px;}
.cat::before{content:""; width:7px; height:7px; border-radius:1px;}
.cat-Politica{color:var(--pol);} .cat-Politica::before{background:var(--pol);}
.cat-Economia{color:var(--eco);} .cat-Economia::before{background:var(--eco);}
.cat-Social{color:var(--soc);}  .cat-Social::before{background:var(--soc);}
.src{font-family:var(--f-mono); font-size:10px; letter-spacing:.8px;
  text-transform:uppercase; color:var(--cream); opacity:.72;}
.time{font-family:var(--f-mono); font-size:10.5px; color:var(--cream-dim);
  margin-left:auto; font-variant-numeric:tabular-nums;}
.wire-title{font-family:var(--f-disp); font-weight:600; font-size:17px;
  line-height:1.3; color:var(--cream);}

/* ---------- Botones ---------- */
.stButton > button, .stDownloadButton > button{
  font-family:var(--f-mono); font-size:10.5px; letter-spacing:1.6px;
  text-transform:uppercase; border-radius:2px; border:1px solid var(--line);
  background:transparent; color:var(--cream-dim); padding:3px 13px; width:auto;
  transition:all .14s ease;}
.stButton > button:hover, .stDownloadButton > button:hover{
  border-color:var(--red); color:var(--red); background:var(--red-soft);
  transform:translateY(-1px);}
.stButton > button:active, .stDownloadButton > button:active{transform:translateY(0);}
.stButton > button:focus, .stDownloadButton > button:focus{box-shadow:none; color:var(--red);}

/* ---------- Controles ---------- */
div[data-baseweb="select"] > div{background:var(--paper-d); border-color:var(--line);
  border-radius:2px; font-family:var(--f-mono); font-size:12px; color:var(--cream);}
.stTextInput input{background:var(--paper-d); border:1px solid var(--line);
  border-radius:2px; font-family:var(--f-mono); font-size:12.5px; color:var(--cream);}
.stTextInput input::placeholder{color:var(--cream-dim);}
[data-testid="stWidgetLabel"] label{font-family:var(--f-mono); font-size:10px;
  letter-spacing:1.8px; text-transform:uppercase; color:var(--cream-dim);}

/* ---------- Visor central ---------- */
.meta-line{font-family:var(--f-mono); font-size:11px; color:var(--cream-dim);
  letter-spacing:.4px; margin-bottom:2px;}
.lead-title{font-family:var(--f-disp); font-weight:600; font-size:21px;
  line-height:1.28; color:var(--cream); margin:3px 0 8px;}
.body-text{font-size:14.5px; line-height:1.62; color:var(--cream);}
.actor{font-size:13.5px; line-height:1.75; color:var(--cream);}
.actor::before{content:"—  "; color:var(--red);}

/* Medidor de urgencia */
.urgencia{display:flex; align-items:center; gap:10px; margin:10px 0 2px;}
.u-lbl{font-family:var(--f-mono); font-size:9.5px; letter-spacing:2px;
  text-transform:uppercase; color:var(--cream-dim);}
.u-blk{width:16px; height:8px; background:var(--line); border-radius:1px;}
.u-blk.on{background:var(--red);}
.u-vig{font-family:var(--f-mono); font-size:10.5px; color:var(--cream-dim);
  margin-left:6px;}
.u-vig b{color:var(--cream); font-weight:600;}

/* ---------- Laboratorio ---------- */
/* El ángulo es una "nota de papel" invertida: crema sobre tinta */
.angle{background:var(--cream); color:#191410; border-radius:3px;
  border-top:3px solid var(--red); padding:14px 16px;
  font-family:var(--f-disp); font-size:15px; line-height:1.5; font-weight:500;
  box-shadow:0 10px 26px rgba(0,0,0,.45); animation:rise .4s ease both;}
.script{display:flex; gap:13px; padding:11px 2px; border-bottom:1px dashed var(--line);
  animation:rise .4s ease both;}
.script:last-child{border-bottom:none;}
.tc{font-family:var(--f-mono); font-size:13px; font-weight:600; color:var(--red);
  min-width:24px; font-variant-numeric:tabular-nums;}
.script-body{font-size:14px; line-height:1.55; color:var(--cream);}
.tc-lbl{font-family:var(--f-mono); font-size:11px; color:var(--red);
  letter-spacing:.4px; display:block; margin-bottom:3px;}
.cta{background:var(--red-soft); border:1px solid rgba(216,64,47,.35);
  border-left:2px solid var(--red); border-radius:3px; padding:13px 15px;
  font-size:14.5px; line-height:1.5; color:var(--cream); font-weight:500;
  animation:rise .4s ease both;}

/* Bloques de copy (st.code trae botón de copiar integrado) */
[data-testid="stCode"], .stCode{border-radius:3px;}
[data-testid="stCode"] pre, pre{background:var(--paper-d2) !important;
  border:1px solid var(--line) !important; border-radius:3px !important;}
[data-testid="stCode"] code, pre code{font-family:var(--f-mono) !important;
  font-size:12.5px !important; color:var(--cream) !important; line-height:1.6 !important;}

/* ---------- Archivo ---------- */
[data-testid="stExpander"]{border:1px solid var(--line); border-radius:3px;
  background:var(--paper-d);}
[data-testid="stExpander"] summary{font-family:var(--f-mono); font-size:12px;
  letter-spacing:.4px; color:var(--cream);}

/* ---------- Estado vacío ---------- */
.empty{font-family:var(--f-mono); font-size:11.5px; letter-spacing:.6px;
  color:var(--cream-dim); border:1px dashed var(--line); border-radius:3px;
  padding:24px 16px; text-align:center; line-height:1.7;}

/* ---------- Cargador y scrollbar ---------- */
.stSpinner > div{border-top-color:var(--red) !important;}
::-webkit-scrollbar{width:9px; height:9px;}
::-webkit-scrollbar-thumb{background:var(--line); border-radius:8px;}
::-webkit-scrollbar-thumb:hover{background:#3a3125;}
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
#  Cabecera de diario
# ============================================================
DIAS = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB", "DOM"]
MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
ahora = datetime.now()
reloj = f"{DIAS[ahora.weekday()]} {ahora.day:02d} {MESES[ahora.month - 1]} · <b>{ahora.strftime('%H:%M')}</b>"
numero_edicion = ahora.timetuple().tm_yday  # número de edición = día del año

st.markdown(
    f"""
    <div class="mast">
        <div class="dial"><span class="dial-sweep"></span><span class="dial-dot"></span></div>
        <div>
            <div class="mast-kicker">Boletín de coyuntura · Colombia · <b>Nº {numero_edicion:03d}</b></div>
            <div class="mast-name">El Radar <em>Político</em></div>
            <div class="mast-sub">Monitoreo de medios en tiempo real — análisis y guionización estratégica</div>
        </div>
        <div class="mast-right">
            <span class="stamp">Uso<br>estratégico</span>
            <div class="mast-meta">
                <span class="clock">{reloj}</span>
                <span class="live"><span class="led"></span>En vivo</span>
            </div>
        </div>
    </div>
    <div class="rule-thick"></div>
    <div class="rule-thin"></div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
#  Cinta de titulares + franja de indicadores
# ============================================================
noticias = cargar_noticias()
archivo = listar_analisis()
fuentes_activas = sorted(set(n["fuente"] for n in noticias))
ultima_senal = noticias[0]["fecha"].split("·")[-1].strip() if noticias else "—"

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
#  PESTAÑA 1 · MONITOREO
# ------------------------------------------------------------
with tab_monitoreo:
    col_radar, col_analisis, col_laboratorio = st.columns([5, 6, 5], gap="large")

    # ---------- COL. 01 · RADAR ----------
    with col_radar:
        st.markdown(
            '<div class="sec"><span class="folio">01</span> Radar de coyuntura</div>',
            unsafe_allow_html=True,
        )

        if not noticias_filtradas:
            st.markdown(
                '<div class="empty">Sin resultados con esos filtros.<br>'
                "Prueba con otra palabra, categoría o medio.</div>",
                unsafe_allow_html=True,
            )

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

    # ---------- COL. 02 · VISOR ----------
    with col_analisis:
        st.markdown(
            '<div class="sec"><span class="folio">02</span> Visor de análisis</div>',
            unsafe_allow_html=True,
        )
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
                # --- Medidor de urgencia + vigencia (si el análisis los trae) ---
                urgencia = int(analisis.get("urgencia") or 0)
                vigencia = analisis.get("vigencia") or ""
                if urgencia:
                    bloques = "".join(
                        f'<span class="u-blk {"on" if i < urgencia else ""}"></span>'
                        for i in range(5)
                    )
                    texto_vigencia = (
                        f'<span class="u-vig">vigencia <b>{vigencia}</b></span>' if vigencia else ""
                    )
                    st.markdown(
                        f'<div class="urgencia"><span class="u-lbl">Urgencia</span>'
                        f"{bloques}{texto_vigencia}</div>",
                        unsafe_allow_html=True,
                    )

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

    # ---------- COL. 03 · LABORATORIO ----------
    with col_laboratorio:
        st.markdown(
            '<div class="sec"><span class="folio">03</span> Laboratorio de narrativas</div>',
            unsafe_allow_html=True,
        )
        analisis = st.session_state.analisis

        if analisis is None:
            st.markdown(
                '<div class="empty">El ángulo, el guion, el CTA y el copy<br>'
                "para redes aparecerán aquí.</div>",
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

            # --- COPY PARA REDES (nuevo): títulos, caption y hashtags con botón copiar ---
            copys = analisis.get("copys") or {}
            if copys:
                st.markdown(
                    '<div class="sub">Copy para redes · pulsa el ícono para copiar</div>',
                    unsafe_allow_html=True,
                )
                titulos = copys.get("titulos_video") or []
                if titulos:
                    st.code(
                        "\n".join(f"{i}. {t}" for i, t in enumerate(titulos, start=1)),
                        language=None,
                    )
                if copys.get("caption"):
                    st.code(copys["caption"], language=None)
                if copys.get("hashtags"):
                    st.code(" ".join(copys["hashtags"]), language=None)
            else:
                st.markdown(
                    '<div class="meta-line">Este análisis es antiguo y no incluye copy '
                    "para redes: vuelve a analizar la noticia para generarlo.</div>",
                    unsafe_allow_html=True,
                )

            # --- Exportar paquete completo como .txt ---
            titulo_actual = (
                st.session_state.noticia_elegida["titulo"]
                if st.session_state.noticia_elegida
                else "Guion"
            )
            st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
            st.download_button(
                "Descargar paquete (.txt)",
                data=guion_a_texto(titulo_actual, analisis, enfoque_visible),
                file_name="paquete-radar-politico.txt",
                mime="text/plain",
            )


# ------------------------------------------------------------
#  PESTAÑA 2 · ARCHIVO
# ------------------------------------------------------------
with tab_archivo:
    st.markdown(
        '<div class="sec"><span class="folio">04</span> Archivo de análisis</div>',
        unsafe_allow_html=True,
    )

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
                copys = datos.get("copys") or {}
                if copys:
                    st.markdown('<div class="sub">Copy para redes</div>', unsafe_allow_html=True)
                    if copys.get("titulos_video"):
                        st.code(
                            "\n".join(
                                f"{j}. {t}" for j, t in enumerate(copys["titulos_video"], start=1)
                            ),
                            language=None,
                        )
                    if copys.get("caption"):
                        st.code(copys["caption"], language=None)
                    if copys.get("hashtags"):
                        st.code(" ".join(copys["hashtags"]), language=None)
                st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
                st.download_button(
                    "Descargar paquete (.txt)",
                    data=guion_a_texto(registro["titulo"], datos, "Archivo"),
                    file_name=f"paquete-{i + 1}.txt",
                    mime="text/plain",
                    key=f"dl_{i}",
                )
