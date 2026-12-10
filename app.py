import os
import psycopg
from flask import Flask, redirect, render_template_string, request

# Leemos la configuración antes de conectar con PostgreSQL.
host = os.environ["DB_HOST"]
app = Flask(__name__)


def conectar():
    return psycopg.connect(
        host=host, dbname="biblioteca", user="biblioteca",
        connect_timeout=5,
    )


with conectar() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS libros (
            id serial PRIMARY KEY,
            titulo text NOT NULL,
            autor text NOT NULL
        )
    """)


@app.get("/")
def inicio():
    # Consultamos los libros y los mostramos en la misma página.
    with conectar() as conn:
        libros = conn.execute(
            "SELECT titulo, autor FROM libros ORDER BY id"
        ).fetchall()
    return render_template_string("""<!doctype html>
<html lang="es">
<meta charset="utf-8">
<title>Biblioteca Exprés</title>
<h1>Biblioteca Exprés</h1>
<form method="post" action="/libros">
  <label>Título <input name="titulo" required></label>
  <label>Autor <input name="autor" required></label>
  <button>Añadir libro</button>
</form>
<h2>Libros guardados</h2>
<ul>{% for titulo, autor in libros %}
  <li>{{ titulo }} — {{ autor }}</li>
{% else %}<li>Todavía no hay libros.</li>{% endfor %}</ul>
</html>""", libros=libros)


@app.post("/libros")
def agregar():
    # Validamos el formulario antes de guardar el libro.
    titulo = request.form.get("titulo", "").strip()
    autor = request.form.get("autor", "").strip()
    if not titulo or not autor:
        return "Indicad título y autor", 400
    with conectar() as conn:
        conn.execute(
            "INSERT INTO libros (titulo, autor) VALUES (%s, %s)",
            (titulo, autor),
        )
    return redirect("/", code=303)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)