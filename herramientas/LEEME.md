# Herramientas para regenerar `data.json` y las fotos

1. `parse.py`: lee el Informe de cumplimiento (docx) y extrae líneas, sectores, fichas, actividades y evidencias → `raw.json`.
2. `fb.py` (+ `fbkey.py`): indexa los informes mensuales de publicaciones de Facebook (docx) por enlace de publicación.
3. `imgs.py`: extrae hasta 2 fotos por publicación usada como evidencia y las comprime en `img/`.
4. `build.py`: arma las metas con sus actividades y fotos.
5. `build2.py`: toma de la matriz de seguimiento (Anexo 002 – B, hojas A.4 y A.6) el avance físico y financiero por programa y lo agrega por sector, línea y plan.

Las rutas de los archivos de entrada están escritas dentro de cada script; ajústelas a la ubicación de los archivos antes de ejecutarlos.
