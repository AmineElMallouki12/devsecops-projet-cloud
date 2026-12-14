"""Application de démonstration DevSecOps : petite API de gestion d'utilisateurs.

Les faiblesses détectées par la SAST en phase 2 ont été corrigées.
Le XSS réfléchi (/search) est conservé VOLONTAIREMENT : non détecté par la SAST,
il servira à montrer l'apport du DAST (OWASP ZAP) en phase 4.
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
  <p>{{ message|safe }}</p>
</body>
</html>
"""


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
    # Faiblesse conservée volontairement : XSS réfléchi (|safe) -> détecté par ZAP en phase 4
    return render_template_string(PAGE, message="Résultats pour : " + name)


if __name__ == "__main__":
    # Correction n°3 et n°4 : debug désactivé par défaut, interface d'écoute configurable
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("APP_HOST", "127.0.0.1")
    app.run(host=host, port=5000, debug=debug)
