#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Buscador de Actores Maliciosos — Flask standalone
Fuente: databoose_full.db (tabla users_full, dump de foro MyBB)
Uso: python app.py  ->  http://127.0.0.1:5000
"""

import os
import re
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify, abort

app = Flask(__name__)

# ── Configuración ─────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ACTORS_DB = os.path.join(BASE_DIR, 'databoose_full.db')  # coloca la BD aquí
MAX_RESULTS = 200

# ── Acceso a BD (solo lectura) ────────────────────────────────────────────────
def get_actors_db():
    conn = sqlite3.connect(f'file:{ACTORS_DB}?mode=ro', uri=True)
    conn.row_factory = sqlite3.Row
    return conn

# ── Helpers ───────────────────────────────────────────────────────────────────
def format_ip(ip_str):
    """Convierte IP en formato hex/entero MyBB a dotted-decimal."""
    if not ip_str or ip_str in ('0', 0):
        return None
    try:
        if isinstance(ip_str, str) and ip_str.startswith('0x'):
            n = int(ip_str, 16)
            return '.'.join(str((n >> (8 * (3 - i))) & 0xFF) for i in range(4))
        # entero plano
        if isinstance(ip_str, str) and ip_str.isdigit() and len(ip_str) > 4:
            n = int(ip_str)
            return '.'.join(str((n >> (8 * (3 - i))) & 0xFF) for i in range(4))
        return ip_str
    except Exception:
        return ip_str

def ts_to_date(ts):
    """Timestamp Unix -> fecha legible."""
    try:
        n = int(ts)
        if n <= 0:
            return None
        return datetime.utcfromtimestamp(n).strftime('%Y-%m-%d %H:%M UTC')
    except Exception:
        return None

def enrich(row):
    """Convierte Row a dict con campos formateados."""
    d = dict(row)
    d['lastip_fmt'] = format_ip(d.get('lastip'))
    d['regip_fmt']  = format_ip(d.get('regip'))
    d['regdate_fmt']    = ts_to_date(d.get('regdate'))
    d['lastactive_fmt'] = ts_to_date(d.get('lastactive'))
    d['lastvisit_fmt']  = ts_to_date(d.get('lastvisit'))
    d['lastpost_fmt']   = ts_to_date(d.get('lastpost'))
    d['birthday_fmt']   = d.get('birthday') or None
    return d

def buscar(termino):
    """Busca por username (todas las palabras deben coincidir)."""
    if not termino or len(termino.strip()) < 2:
        return []
    termino = termino.strip()
    if not re.match(r'^[\w\s@.\-]+$', termino, re.UNICODE):
        return []
    palabras = [p for p in termino.lower().split() if p]
    if not palabras:
        return []
    conn = get_actors_db()
    conds = ' AND '.join(['(LOWER(username) LIKE ? OR LOWER(email) LIKE ?)'] * len(palabras))
    params = []
    for p in palabras:
        params.extend([f'%{p}%', f'%{p}%'])
    sql = f"""
        SELECT uid, username, email, usergroup, usertitle, postnum, threadnum,
               reputation, regdate, lastactive, lastvisit, lastpost,
               website, skype, google, birthday, regip, lastip, timezone,
               language, signature, warningpoints
        FROM users_full
        WHERE {conds}
        ORDER BY CAST(reputation AS INTEGER) DESC, username ASC
        LIMIT {MAX_RESULTS}
    """
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [enrich(r) for r in rows]

# ── Rutas ─────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html', max_results=MAX_RESULTS)

@app.route('/api/buscar')
def api_buscar():
    termino = request.args.get('q', '').strip()
    if len(termino) < 2:
        return jsonify({'error': 'Mínimo 2 caracteres', 'resultados': [], 'total': 0}), 400
    if not re.match(r'^[\w\s@.\-]+$', termino, re.UNICODE):
        return jsonify({'error': 'Caracteres no permitidos', 'resultados': [], 'total': 0}), 400
    res = buscar(termino)
    return jsonify({'resultados': res, 'total': len(res), 'termino': termino})

@app.route('/api/actor/<uid>')
def api_actor(uid):
    if not str(uid).isdigit():
        abort(400)
    conn = get_actors_db()
    row = conn.execute("SELECT * FROM users_full WHERE uid=? LIMIT 1", (uid,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'No encontrado'}), 404
    d = enrich(row)
    clean = {k: v for k, v in d.items()
             if isinstance(v, (str, int, float, bool, type(None))) and v not in ('', None, '0')}
    return jsonify(clean)

@app.route('/api/stats')
def api_stats():
    conn = get_actors_db()
    total = conn.execute("SELECT COUNT(*) FROM users_full").fetchone()[0]
    conn.close()
    return jsonify({'total': total})

if __name__ == '__main__':
    if not os.path.exists(ACTORS_DB):
        print(f'[!] No se encontró la BD en: {ACTORS_DB}')
        print('    Copia databoose_full.db a esta carpeta.')
    app.run(debug=True, host='127.0.0.1', port=5000)
