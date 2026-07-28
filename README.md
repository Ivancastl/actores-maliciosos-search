# Buscador de Actores Maliciosos

App Flask independiente para buscar usuarios en `databoose_full.db` (dump de foro MyBB, tabla `users_full`).

## Clonar el repositorio

```bash
git clone https://github.com/Ivancastl/actores-maliciosos-search.git
cd actores-maliciosos-search
git lfs install
git lfs pull
```

## Instalación

```bash
pip install -r requirements.txt
python app.py
```

Abre:

```
http://127.0.0.1:5000
```

## Estructura

```
actores-maliciosos-search/
├── app.py                 # Backend Flask (BD en modo solo lectura)
├── requirements.txt
├── templates/
│   └── index.html         # Interfaz web
├── databoose_full.db      # Base de datos (Git LFS)
└── README.md
```

## Endpoints

- `/` - Interfaz web.
- `/api/buscar?q=texto` - Busca por usuario o correo electrónico.
- `/api/actor/<uid>` - Muestra el detalle completo de un actor.
- `/api/stats` - Devuelve el total de registros.

## Notas

- La base de datos se abre en modo **solo lectura**.
- Las direcciones IP almacenadas en formato hexadecimal o entero de MyBB se convierten automáticamente a formato IPv4.
- Los timestamps Unix se muestran como fechas legibles (UTC).
- El límite por búsqueda es de **200 resultados** (configurable mediante `MAX_RESULTS`).
- Para producción se recomienda utilizar **Gunicorn** o **uWSGI** y desactivar `debug=True`.