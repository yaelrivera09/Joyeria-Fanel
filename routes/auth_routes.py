import logging
import time
import random
import string
from flask import Blueprint, render_template, request, redirect, session, flash
from database.db import get_connection
from flask_bcrypt import Bcrypt
from utils.mailer import generar_pin, enviar_pin

logger = logging.getLogger(__name__)
auth = Blueprint("auth", __name__)
bcrypt = Bcrypt()

PIN_EXPIRY_SECONDS = 600  # 10 minutos


# ── LOGIN ──────────────────────────────────────────────────────────────────────

@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Ingresa correo y contraseña.", "error")
            return render_template("login.html")

        conn = cur = None
        try:
            conn = get_connection()
            cur  = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM usuarios WHERE email=%s", (email,))
            user = cur.fetchone()
        except Exception as e:
            logger.error(f"Error en login: {e}")
            flash("Error interno. Intenta más tarde.", "error")
            return render_template("login.html")
        finally:
            if cur:  cur.close()
            if conn: conn.close()

        if user and bcrypt.check_password_hash(user["password"], password):
            session["usuario_id"]     = user["id_usuario"]
            session["usuario_nombre"] = user["nombre"]
            session["usuario_rol"]    = user.get("rol", "cliente")
            if user.get("rol") == "admin":
                return redirect("/admin")
            return redirect("/")
        else:
            flash("Correo o contraseña incorrectos.", "error")

    return render_template("login.html")


# ── REGISTRO – paso 1: formulario ─────────────────────────────────────────────

@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nombre    = request.form.get("nombre", "").strip()
        email     = request.form.get("email", "").strip().lower()
        password  = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not nombre or not email or not password or not password2:
            flash("Todos los campos son obligatorios.", "error")
            return render_template("register.html")
        if len(password) < 6:
            flash("La contraseña debe tener al menos 6 caracteres.", "error")
            return render_template("register.html")
        if password != password2:
            flash("Las contraseñas no coinciden.", "error")
            return render_template("register.html")

        # Verificar si el correo ya existe
        conn = cur = None
        try:
            conn = get_connection()
            cur  = conn.cursor(dictionary=True)
            cur.execute("SELECT id_usuario FROM usuarios WHERE email=%s", (email,))
            existente = cur.fetchone()
        except Exception as e:
            logger.error(f"Error verificando email: {e}")
            flash("Error interno. Intenta más tarde.", "error")
            return render_template("register.html")
        finally:
            if cur:  cur.close()
            if conn: conn.close()

        if existente:
            flash("Ese correo ya está registrado.", "error")
            return render_template("register.html")

        # Guardar datos en sesión y enviar PIN
        pin = generar_pin()
        session["pending_register"] = {
            "nombre":   nombre,
            "email":    email,
            "password": bcrypt.generate_password_hash(password).decode("utf-8"),
            "pin":      pin,
            "expiry":   time.time() + PIN_EXPIRY_SECONDS
        }

        enviado = enviar_pin(email, nombre, pin)
        if not enviado:
            flash("No se pudo enviar el correo de verificación. Verifica tu dirección.", "error")
            return render_template("register.html")

        flash(f"Te enviamos un código de 6 dígitos a {email}. Revisa tu bandeja (y spam).", "success")
        return redirect("/verificar_pin")

    return render_template("register.html")


# ── REGISTRO – paso 2: verificar PIN ──────────────────────────────────────────

@auth.route("/verificar_pin", methods=["GET", "POST"])
def verificar_pin():
    pending = session.get("pending_register")
    if not pending:
        flash("Primero completa el formulario de registro.", "error")
        return redirect("/register")

    if time.time() > pending["expiry"]:
        session.pop("pending_register", None)
        flash("El código expiró. Vuelve a registrarte.", "error")
        return redirect("/register")

    if request.method == "POST":
        pin_ingresado = request.form.get("pin", "").strip()

        if pin_ingresado != pending["pin"]:
            flash("Código incorrecto. Inténtalo de nuevo.", "error")
        else:
            # ── Paso 1: crear el usuario ───────────────────────────────────
            usuario_id     = None
            usuario_nombre = pending["nombre"]
            usuario_rol    = "cliente"
            conn = cur = None
            try:
                conn = get_connection()
                cur  = conn.cursor(dictionary=True)
                cur.execute(
                    "INSERT INTO usuarios (nombre, email, password) VALUES (%s, %s, %s)",
                    (pending["nombre"], pending["email"], pending["password"])
                )
                conn.commit()
                usuario_id = cur.lastrowid
                logger.info(f"Usuario creado id={usuario_id}")
            except Exception as e:
                logger.error(f"Error creando usuario: {e}")
                flash("Error al crear la cuenta. Intenta de nuevo.", "error")
            finally:
                if cur:  cur.close()
                if conn: conn.close()

            if not usuario_id:
                # No se pudo crear, mostrar error y quedarse en la página
                minutos_restantes = max(0, int((pending["expiry"] - time.time()) / 60))
                return render_template("verificar_pin.html",
                                       email=pending["email"],
                                       minutos=minutos_restantes)

            # ── Paso 2: crear cupón de bienvenida ─────────────────────────
            codigo_bienvenida = None
            conn2 = cur2 = None
            try:
                codigo_bienvenida = "".join(random.choices(
                    string.ascii_uppercase + string.digits, k=6
                ))
                conn2 = get_connection()
                cur2  = conn2.cursor()
                cur2.execute(
                    """INSERT INTO codigos_descuento
                       (codigo, porcentaje, activo, usos_maximos, usos_actuales)
                       VALUES (%s, 10, 1, 1, 0)""",
                    (codigo_bienvenida,)
                )
                conn2.commit()
                logger.info(f"Cupón bienvenida creado: {codigo_bienvenida}")
            except Exception as e:
                logger.error(f"Error creando cupón bienvenida: {e}")
                codigo_bienvenida = None  # No bloquea el registro
            finally:
                if cur2:  cur2.close()
                if conn2: conn2.close()

            # ── Paso 3: iniciar sesión automáticamente ────────────────────
            session.pop("pending_register", None)
            session["usuario_id"]     = usuario_id
            session["usuario_nombre"] = usuario_nombre
            session["usuario_rol"]    = usuario_rol

            if codigo_bienvenida:
                session["cupon_bienvenida"] = codigo_bienvenida
                return redirect("/bienvenida")
            else:
                flash("✅ ¡Cuenta creada! Ya iniciaste sesión.", "success")
                return redirect("/")

    minutos_restantes = max(0, int((pending["expiry"] - time.time()) / 60))
    return render_template("verificar_pin.html",
                           email=pending["email"],
                           minutos=minutos_restantes)


# ── Reenviar PIN ───────────────────────────────────────────────────────────────

@auth.route("/reenviar_pin", methods=["POST"])
def reenviar_pin():
    pending = session.get("pending_register")
    if not pending:
        return redirect("/register")

    nuevo_pin = generar_pin()
    pending["pin"]    = nuevo_pin
    pending["expiry"] = time.time() + PIN_EXPIRY_SECONDS
    session["pending_register"] = pending

    enviado = enviar_pin(pending["email"], pending["nombre"], nuevo_pin)
    if enviado:
        flash("Te enviamos un nuevo código.", "success")
    else:
        flash("No se pudo reenviar el correo. Intenta más tarde.", "error")

    return redirect("/verificar_pin")
