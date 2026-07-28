# Buscador de Actores Maliciosos

App Flask independiente para buscar usuarios en `databoose_full.db` (dump de foro MyBB, tabla `users_full`).

## Instalación
```bash
pip install -r requirements.txt
# Copia databoose_full.db a esta misma carpeta (junto a app.py)
python app.py
```
Abre http://127.0.0.1:5000

## Estructura
```
actores_app/
├── app.py                 # backend Flask (BD en modo solo-lectura)
├── requirements.txt
├── templates/
│   └── index.html         # interfaz (dark UI, tarjetas + modal de detalle)
└── databoose_full.db      # <-- colócala aquí (no incluida)
```

## Endpoints
- `/`                    interfaz web
- `/api/buscar?q=texto`  busca por username o email (todas las palabras deben coincidir)
- `/api/actor/<uid>`     detalle completo de un actor
- `/api/stats`           total de registros

## Notas
- La BD se abre en modo `ro` (solo lectura).
- IPs en formato hex/entero MyBB se convierten a dotted-decimal automáticamente.
- Timestamps Unix se formatean a fecha legible (UTC).
- Límite de 200 resultados por búsqueda (configurable en `MAX_RESULTS`).
- Para producción: usa gunicorn/uwsgi y desactiva `debug=True`.
