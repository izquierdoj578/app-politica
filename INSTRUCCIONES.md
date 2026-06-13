# 🧭 Manual paso a paso (para principiantes)

Este manual asume que **nunca** has programado. Sigue los pasos en orden.
Cada comando va dentro de la terminal (PowerShell en Windows).

---

## Paso 0 · Instala Python (solo una vez)

1. Ve a https://www.python.org/downloads/
2. Descarga la versión más reciente para Windows.
3. **MUY IMPORTANTE:** al instalar, marca la casilla
   **"Add Python to PATH"** antes de pulsar "Install Now".
4. Para comprobar que quedó bien, abre PowerShell y escribe:

   ```powershell
   python --version
   ```

   Debe aparecer algo como `Python 3.12.x`.

---

## Paso 1 · Abre la carpeta del proyecto en la terminal

1. Abre PowerShell.
2. Ve a la carpeta del proyecto (ajusta la ruta si la moviste):

   ```powershell
   cd "C:\Users\franc\OneDrive\Desktop\Claude code - app politica"
   ```

---

## Paso 2 · Instala las dependencias (solo una vez)

```powershell
pip install -r requirements.txt
```

Esto descarga las 3 piezas que la app necesita (Streamlit, feedparser,
anthropic). Espera a que termine; puede tardar uno o dos minutos.

---

## Paso 3 · Consigue tu clave de IA (ANTHROPIC_API_KEY)

1. Entra a https://console.anthropic.com/
2. Crea una cuenta (o inicia sesión).
3. Ve a **API Keys** → **Create Key**.
4. Copia la clave (empieza con `sk-ant-...`). **Guárdala bien**, solo
   se muestra una vez.

> 💡 Necesitas tener saldo/crédito en tu cuenta de Anthropic para que la
> IA funcione. Cada análisis consume "tokens" (céntimos), pero la app
> usa una **caché** para no cobrarte dos veces por la misma noticia.

---

## Paso 4 · Configura la clave en tu computadora

En la **misma** ventana de PowerShell donde vas a ejecutar la app, escribe
(reemplaza `TU_CLAVE_AQUI` por la clave real):

```powershell
$env:ANTHROPIC_API_KEY = "TU_CLAVE_AQUI"
```

> ⚠️ Esto dura solo mientras esa ventana esté abierta. Si cierras
> PowerShell, vuelve a escribir esta línea la próxima vez.
>
> **Para no repetirlo cada vez** (opcional), guárdala de forma permanente:
>
> ```powershell
> setx ANTHROPIC_API_KEY "TU_CLAVE_AQUI"
> ```
>
> Luego **cierra y vuelve a abrir** PowerShell para que tome efecto.

---

## Paso 5 · ¡Ejecuta la app!

```powershell
streamlit run app.py
```

Se abrirá tu navegador en `http://localhost:8501` con el Dashboard.
Si no se abre solo, copia esa dirección en tu navegador.

Para **detener** la app: vuelve a PowerShell y pulsa `Ctrl + C`.

---

## Cómo se usa el Dashboard

1. En la columna izquierda verás las noticias (Radar de Coyuntura).
2. Pulsa **🔍 Analizar** en la noticia que te interese.
3. En el centro aparece el análisis estratégico.
4. A la derecha aparecen el ángulo, el guion y el llamado a la acción.
5. ¿Noticias viejas? Pulsa **🔄 Actualizar noticias**.

---

## Personalizar (sin romper nada)

| Quiero cambiar… | Edito este archivo | Qué busco |
|-----------------|--------------------|-----------|
| Colores y fuente | `.streamlit/config.toml` | las líneas con `Color` |
| Qué medios aparecen | `backend/fuentes.py` | la lista `FUENTES_RSS` |
| El tono de la IA | `backend/cerebro_ia.py` | el texto `SYSTEM_PROMPT` |
| Ancho de columnas | `app.py` | la línea `st.columns([5, 6, 5])` |

Después de editar y guardar, recarga la página del navegador (o pulsa
"Rerun" arriba a la derecha en Streamlit).

---

## Publicar en internet gratis (opcional)

1. Sube el proyecto a un repositorio de GitHub.
2. Entra a https://share.streamlit.io/ con tu cuenta de GitHub.
3. Pulsa **New app**, elige tu repositorio y el archivo `app.py`.
4. En **Advanced settings → Secrets**, pega tu clave así:

   ```toml
   ANTHROPIC_API_KEY = "TU_CLAVE_AQUI"
   ```

5. Pulsa **Deploy**. En un par de minutos tendrás un enlace público.

> 🔒 Nunca subas tu clave dentro del código. El archivo `.gitignore` ya
> está configurado para proteger tus secretos.

---

## Problemas comunes

| Síntoma | Solución |
|---------|----------|
| `'streamlit' no se reconoce…` | Repite el Paso 2; asegúrate de marcar "Add Python to PATH" en el Paso 0. |
| `No se pudo generar el análisis` | Revisa la clave (Paso 4) y que tengas internet y saldo en Anthropic. |
| No aparecen noticias | Una fuente RSS pudo cambiar. Edita `backend/fuentes.py`. |
| La app no abre en el navegador | Copia manualmente `http://localhost:8501`. |
