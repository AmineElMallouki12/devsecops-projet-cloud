"""Application de démonstration DevSecOps : petite API de gestion d'utilisateurs.

ATTENTION : contient des faiblesses VOLONTAIRES (projet pédagogique).
Elles seront détectées par la chaîne DevSecOps dans les phases suivantes.
"""
import os

import psycopg2
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Faiblesse volontaire n°1 : secret codé en dur
app.config["SECRET_KEY"] = "dev-secret-key-123456"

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
    # Faiblesse volontaire n°2 : injection SQL (concaténation de chaîne)
    query = "SELECT id, name, email FROM users WHERE name = '" + name + "'"
    with get_db() as conn, conn.cursor() as cur:
        cur.execute(query)
        rows = cur.fetchall()
    return jsonify([{"id": r[0], "name": r[1], "email": r[2]} for r in rows])


@app.route("/search")
def search_page():
    name = request.args.get("name", "")
    # Faiblesse volontaire n°3 : XSS réfléchi (|safe dans le template)
    return render_template_string(PAGE, message="Résultats pour : " + name)


if __name__ == "__main__":
    # Faiblesse volontaire n°4 : mode debug + écoute sur toutes les interfaces
    app.run(host="0.0.0.0", port=5000, debug=True)
