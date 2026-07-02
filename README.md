# 📡 Radar Político — Dashboard de Comunicación Estratégica

Aplicación de escritorio/web que muestra las noticias más relevantes de
Colombia en tiempo real y, con un clic, genera **análisis estratégico** y
**guiones para redes sociales** usando inteligencia artificial (Claude de
Anthropic).

## ¿Qué hace?

El Dashboard tiene tres columnas:

| Columna | Qué muestra |
|--------|-------------|
| 🗞️ **Radar de Coyuntura** | Titulares en vivo de medios colombianos (RSS), con fuente, fecha y categoría. |
| 🧠 **Visor de Análisis** | Al pulsar «Analizar»: contexto histórico, actores y por qué importa. |
| 🎬 **Laboratorio de Narrativas** | Ángulo recomendado, guion base y llamado a la acción (CTA). |

## Arquitectura (resumen)

| Componente | Herramienta | Archivo |
|-----------|-------------|---------|
| Frontend (visual) | Streamlit | `app.py` |
| Fuentes de noticias | RSS configurables | `backend/fuentes.py` |
| Descarga de noticias | feedparser | `backend/noticias.py` |
| Cerebro IA | Google Gemini (gratis, `gemini-2.0-flash`) | `backend/cerebro_ia.py` |
| Caché (ahorra tokens) | SQLite | `backend/cache_db.py` |
| Tema visual | config de Streamlit | `.streamlit/config.toml` |

## Instalación rápida

```bash
pip install -r requirements.txt
streamlit run app.py
```

> Necesitas configurar tu clave **gratuita** `GEMINI_API_KEY`. El manual completo,
> paso a paso y para principiantes, está en **[INSTRUCCIONES.md](INSTRUCCIONES.md)**.

## Personalización sin saber programar

- **Colores y fuente:** edita `.streamlit/config.toml`.
- **Medios de noticias:** edita la lista en `backend/fuentes.py`.
- **Personalidad de la IA:** edita el texto `SYSTEM_PROMPT` en `backend/cerebro_ia.py`.

## Licencia

MIT.
