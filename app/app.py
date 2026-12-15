"""Application de démonstration DevSecOps : petite API de gestion d'utilisateurs.

Les faiblesses détectées par la SAST (phase 2) et par le DAST OWASP ZAP (phase 4)
ont été corrigées.
"""
import os
import secrets

import psycopg2
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Correction n°1 : le secret vient de l'environnement (jamais dans le code)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://appuser:apppass@db:5432/appdb"
)

PAGE = """
<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><title>DevSecOps Demo</title></head>
<body>
  <h1>Annuaire des utilisateurs</h1>
  <form action="/search">
    <input name="name" placeholder="Nom">
    <button>Rechercher</button>
  </form>
  <p>{{ message }}</p>
</body>
</html>
"""


@app.after_request
def security_headers(response):
    # Correction n°6 : en-têtes de sécurité HTTP (alertes WARN de ZAP)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; base-uri 'self'; object-src 'none'; "
        "frame-ancestors 'none'; form-action 'self'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Embedder-Policy"] = "require-corp"
    return response


def get_db():
    return psycopg2.connect(DATABASE_URL)


@app.route("/")
def index():
    return render_template_string(PAGE, message="Bienvenue !")


@app.route("/api/health")
def health():
    return jsonify(status="ok")


@app.route("/api/users")
def list_users():
    with get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, name, email FROM users ORDER BY id")
        rows = cur.fetchall()
    return jsonify([{"id": r[0], "name": r[1], "email": r[2]} for r in rows])


@app.route("/api/users/search")
def search_users():
    name = request.args.get("name", "")
    # Correction n°2 : requête paramétrée (la valeur n'est jamais collée dans le SQL)
    query = "SELECT id, name, email FROM users WHERE name = %s"
    with get_db() as conn, conn.cursor() as cur:
        cur.execute(query, (name,))
        rows = cur.fetchall()
    return jsonify([{"id": r[0], "name": r[1], "email": r[2]} for r in rows])


@app.route("/search")
def search_page():
    name = request.args.get("name", "")
    # Correction n°5 : XSS réfléchi détecté par ZAP -> plus de filtre |safe,
    # Jinja2 échappe automatiquement le texte saisi par l'utilisateur
    return render_template_string(PAGE, message="Résultats pour : " + name)


if __name__ == "__main__":
    # Correction n°3 et n°4 : debug désactivé par défaut, interface d'écoute configurable
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("APP_HOST", "127.0.0.1")
    app.run(host=host, port=5000, debug=debug)
