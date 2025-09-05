from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
import os

app = Flask(__name__)
app.secret_key = "clave_secreta_super_segura"  # Necesaria para sesiones

# 📌 Config DB (local o hosting)
# Para producción: postgresql://usuario:password@host:puerto/base
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "postgresql://postgres:1234@localhost:5432/formdb"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# 📌 Modelo
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    ci = db.Column(db.String(11), unique=True, nullable=False)
    fecha_envio = db.Column(db.String(20))
    provincia = db.Column(db.String(50))
    correo = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    firma = db.Column(db.Text)  # Base64 de la firma

with app.app_context():
    db.create_all()

# ---------------- RUTAS ----------------

@app.route("/")
def index():
    if "ci" not in session:
        return redirect(url_for("login"))
    usuario = Usuario.query.filter_by(ci=session["ci"]).first()
    return render_template("perfil.html", usuario=usuario)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        ci = request.form["ci"]
        usuario = Usuario.query.filter_by(ci=ci).first()
        if usuario:
            session["ci"] = ci
            return redirect(url_for("index"))
        else:
            return "❌ CI no registrado. Debes crear tu usuario."
    return render_template("login.html")

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        try:
            usuario = Usuario(
                nombre=request.form["nombre"],
                ci=request.form["ci"],
                fecha_envio=request.form["fecha"],
                provincia=request.form["provincia"],
                correo=request.form["correo"],
                telefono=request.form["telefono"],
                firma=request.form["firma"],
            )
            db.session.add(usuario)
            db.session.commit()
            return redirect(url_for("login"))
        except IntegrityError:
            db.session.rollback()
            return "⚠️ Ese CI ya está registrado."
    return render_template("form.html")

@app.route("/editar", methods=["POST"])
def editar():
    if "ci" not in session:
        return redirect(url_for("login"))
    usuario = Usuario.query.filter_by(ci=session["ci"]).first()
    if usuario:
        usuario.nombre = request.form["nombre"]
        usuario.fecha_envio = request.form["fecha"]
        usuario.provincia = request.form["provincia"]
        usuario.correo = request.form["correo"]
        usuario.telefono = request.form["telefono"]
        usuario.firma = request.form["firma"]
        db.session.commit()
    return redirect(url_for("index"))

@app.route("/logout")
def logout():
    session.pop("ci", None)
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)