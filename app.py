import os
import logging
from flask import Flask, render_template, session, request, redirect, flash, url_for
from werkzeug.utils import secure_filename
from database.db import get_connection
from routes.auth_routes import auth
from config import SECRET_KEY, WHATSAPP_PHONE, ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH

# ─── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s"
)
logger = logging.getLogger(__name__)

# ─── App ───────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

app.register_blueprint(auth)

@app.after_request
def no_cache(response):
    """Evita que el navegador cachee páginas, así el botón Atrás siempre recarga datos frescos."""
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

UPLOAD_FOLDER = os.path.join("static", "images", "products")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ─── Helpers ───────────────────────────────────────────────────────────────────

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def admin_required():
    """Devuelve redirect si el usuario no es admin, None si está permitido."""
    if session.get("usuario_rol") != "admin":
        return redirect("/")
    return None


def recalcular_total_pedido(pedido_id):
    """Recalcula el total de un pedido aplicando el descuento guardado."""
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            "SELECT SUM(precio * cantidad) AS subtotal FROM pedido_productos WHERE id_pedido=%s",
            (pedido_id,)
        )
        row = cur.fetchone()
        subtotal = float(row["subtotal"]) if row["subtotal"] else 0.0

        cur.execute("SELECT descuento FROM pedidos WHERE id_pedido=%s", (pedido_id,))
        pedido = cur.fetchone()
        descuento = float(pedido["descuento"]) if pedido and pedido["descuento"] else 0.0

        total = subtotal * (1 - descuento / 100) if descuento > 0 else subtotal

        cur.execute("UPDATE pedidos SET total=%s WHERE id_pedido=%s", (round(total, 2), pedido_id))
        conn.commit()
    except Exception as e:
        logger.error(f"Error recalculando pedido {pedido_id}: {e}")
    finally:
        if cur:  cur.close()
        if conn: conn.close()


def guardar_pedido(usuario_id, carrito, total, descuento, nombre_cliente=None):
    """Inserta el pedido y sus líneas; devuelve el id del pedido creado."""
    total_final = round(total * (1 - descuento / 100), 2) if descuento > 0 else round(total, 2)
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO pedidos (id_usuario, total, descuento, nombre_cliente) VALUES (%s,%s,%s,%s)",
            (usuario_id, total_final, descuento, nombre_cliente)
        )
        pedido_id = cur.lastrowid

        for item in carrito:
            cur.execute("SELECT precio FROM productos WHERE id_producto=%s", (item["producto_id"],))
            prod = cur.fetchone()
            if prod:
                cur.execute(
                    "INSERT INTO pedido_productos (id_pedido,id_producto,cantidad,precio) VALUES (%s,%s,%s,%s)",
                    (pedido_id, item["producto_id"], item["cantidad"], prod[0])
                )

        conn.commit()

        # Decrementar uso del cupón
        cupon_id = session.get("cupon_id")
        if cupon_id:
            try:
                conn2 = get_connection()
                cur2  = conn2.cursor()
                cur2.execute("""
                    UPDATE codigos_descuento
                    SET usos_actuales = usos_actuales + 1,
                        activo = CASE
                            WHEN usos_maximos IS NOT NULL
                                 AND (usos_actuales + 1) >= usos_maximos THEN 0
                            ELSE activo
                        END
                    WHERE id_codigo = %s
                """, (cupon_id,))
                conn2.commit()
            except Exception as e2:
                logger.error(f"Error decrementando cupón {cupon_id}: {e2}")
            finally:
                cur2.close(); conn2.close()
            session.pop("cupon_id", None)

        return pedido_id
    except Exception as e:
        logger.error(f"Error guardando pedido: {e}")
        conn.rollback()
        raise
    finally:
        if cur:  cur.close()
        if conn: conn.close()


def get_carrito_productos():
    """Lee el carrito de sesión y devuelve (productos_detalle, total)."""
    carrito = session.get("carrito", [])
    if not carrito:
        return [], 0

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    productos = []
    total = 0
    try:
        for item in carrito:
            cur.execute("SELECT * FROM productos WHERE id_producto=%s", (item["producto_id"],))
            prod = cur.fetchone()
            if prod:
                prod["precio"]   = float(prod["precio"])   # Decimal → float
                prod["cantidad"] = item["cantidad"]
                prod["subtotal"] = round(prod["precio"] * item["cantidad"], 2)
                total += prod["subtotal"]
                productos.append(prod)
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return productos, round(float(total), 2)



# ─── Bienvenida con cupón ──────────────────────────────────────────────────────

@app.route("/bienvenida")
def bienvenida():
    cupon = session.pop("cupon_bienvenida", None)
    if not cupon:
        return redirect("/login")
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    except Exception:
        categorias = []
    finally:
        if cur: cur.close()
        if conn: conn.close()
    return render_template("bienvenida.html", cupon=cupon, categorias=categorias)


# ─── Rutas públicas ────────────────────────────────────────────────────────────

SORT_OPTIONS = {
    "az":          "p.nombre ASC",
    "za":          "p.nombre DESC",
    "precio_asc":  "p.precio ASC",
    "precio_desc": "p.precio DESC",
    "nuevo":       "p.id_producto DESC",
}

def get_imagenes_producto(cur, producto_id):
    cur.execute("SELECT imagen FROM producto_imagenes WHERE id_producto=%s ORDER BY orden", (producto_id,))
    rows = cur.fetchall()
    return [r["imagen"] for r in rows]

@app.route("/")
def home():
    session.pop("descuento", None)
    session.pop("mensaje_codigo", None)
    orden = request.args.get("orden", "nuevo")
    order_sql = SORT_OPTIONS.get(orden, "p.id_producto DESC")
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
        base = f"""
            SELECT p.*,
                   GROUP_CONCAT(pi.imagen ORDER BY pi.orden SEPARATOR '|') AS imagenes_extra
            FROM productos p
            LEFT JOIN producto_imagenes pi ON pi.id_producto = p.id_producto
            WHERE p.stock > 0
        """
        cur.execute(base + f" AND p.destacado=TRUE GROUP BY p.id_producto ORDER BY {order_sql}")
        destacados = cur.fetchall()
        cur.execute(base + f" GROUP BY p.id_producto ORDER BY {order_sql}")
        productos = cur.fetchall()
    except Exception as e:
        logger.error(f"Error en home: {e}")
        categorias, destacados, productos = [], [], []
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return render_template("index.html", categorias=categorias, destacados=destacados,
                           productos=productos, orden=orden)


@app.route("/producto/<int:id>")
def producto(id):
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM productos WHERE id_producto=%s", (id,))
        prod = cur.fetchone()
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
        imagenes = []
        resenas   = []
        promedio  = 0
        if prod:
            cur.execute("SELECT * FROM producto_imagenes WHERE id_producto=%s ORDER BY es_principal DESC, orden", (id,))
            rows = cur.fetchall()
            imagenes = [r["imagen"] for r in rows]
            if not imagenes and prod.get("imagen"):
                imagenes = [prod["imagen"]]
            cur.execute("""
                SELECT r.*, u.nombre as usuario_nombre
                FROM resenas r JOIN usuarios u ON u.id_usuario = r.id_usuario
                WHERE r.id_producto=%s ORDER BY r.fecha DESC
            """, (id,))
            resenas = cur.fetchall()
            if resenas:
                promedio = round(sum(r["calificacion"] for r in resenas) / len(resenas), 1)
    except Exception as e:
        logger.error(f"Error en producto {id}: {e}")
        prod, categorias, imagenes, resenas, promedio = None, [], [], [], 0
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    if not prod:
        flash("Producto no encontrado.", "error")
        return redirect("/")

    ya_reseno = any(r["id_usuario"] == session.get("usuario_id") for r in resenas)
    return render_template("product.html", producto=prod, categorias=categorias,
                           imagenes=imagenes, resenas=resenas, promedio=promedio,
                           ya_reseno=ya_reseno)


@app.route("/categoria/<int:id>")
def categoria(id):
    orden = request.args.get("orden", "nuevo")
    order_sql = SORT_OPTIONS.get(orden, "p.id_producto DESC")
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
        cur.execute(f"""
            SELECT p.*,
                   GROUP_CONCAT(pi.imagen ORDER BY pi.orden SEPARATOR '|') AS imagenes_extra
            FROM productos p
            LEFT JOIN producto_imagenes pi ON pi.id_producto = p.id_producto
            WHERE p.id_categoria=%s AND p.stock > 0
            GROUP BY p.id_producto ORDER BY {order_sql}
        """, (id,))
        productos = cur.fetchall()
        cat_actual = next((c for c in categorias if c["id_categoria"] == id), None)
    except Exception as e:
        logger.error(f"Error en categoria {id}: {e}")
        categorias, productos, cat_actual = [], [], None
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return render_template("category.html", categorias=categorias, productos=productos, categoria=cat_actual, orden=orden)


@app.route("/buscar")
def buscar():
    query = request.args.get("q", "").strip()
    orden = request.args.get("orden", "nuevo")
    order_sql = SORT_OPTIONS.get(orden, "p.id_producto DESC")
    productos, categorias = [], []
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        if query:
            cur.execute(f"""
                SELECT p.*,
                       GROUP_CONCAT(pi.imagen ORDER BY pi.orden SEPARATOR '|') AS imagenes_extra
                FROM productos p
                LEFT JOIN producto_imagenes pi ON pi.id_producto = p.id_producto
                WHERE (p.nombre LIKE %s OR p.descripcion LIKE %s) AND p.stock > 0
                GROUP BY p.id_producto ORDER BY {order_sql}
            """, (f"%{query}%", f"%{query}%"))
            productos = cur.fetchall()
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    except Exception as e:
        logger.error(f"Error en búsqueda '{query}': {e}")
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return render_template("search.html", productos=productos, categorias=categorias, query=query, orden=orden)


# ─── Carrito ───────────────────────────────────────────────────────────────────

@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():
    try:
        producto_id = str(int(request.form["producto_id"]))  # valida que sea entero
        cantidad = max(1, int(request.form.get("cantidad", 1)))
    except (ValueError, KeyError):
        flash("Solicitud inválida.", "error")
        return redirect(request.referrer or "/")

    carrito = session.get("carrito", [])
    encontrado = False
    for item in carrito:
        if item["producto_id"] == producto_id:
            item["cantidad"] += cantidad
            encontrado = True
            break
    if not encontrado:
        carrito.append({"producto_id": producto_id, "cantidad": cantidad})

    session["carrito"] = carrito
    session["producto_agregado"] = True
    # Redirige de vuelta al producto para que el toast aparezca correctamente
    return redirect(f"/producto/{producto_id}")


@app.route("/carrito")
def carrito():
    productos, total = get_carrito_productos()
    descuento = float(session.get("descuento", 0))
    total     = float(total)
    total_final = round(total * (1 - descuento / 100), 2) if descuento > 0 else total

    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    except Exception:
        categorias = []
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return render_template(
        "cart.html",
        productos=productos,
        total=total,
        total_final=total_final,
        descuento=descuento,
        categorias=categorias
    )


@app.route("/sumar/<int:id>")
def sumar(id):
    carrito = session.get("carrito", [])
    for item in carrito:
        if int(item["producto_id"]) == id:
            item["cantidad"] += 1
            break
    session["carrito"] = carrito
    session.modified = True
    return redirect("/carrito")


@app.route("/restar/<int:id>")
def restar(id):
    carrito = session.get("carrito", [])
    for item in carrito:
        if int(item["producto_id"]) == id and item["cantidad"] > 1:
            item["cantidad"] -= 1
            break
    session["carrito"] = carrito
    session.modified = True
    return redirect("/carrito")


@app.route("/eliminar/<int:id>")
def eliminar(id):
    carrito = session.get("carrito", [])
    session["carrito"] = [item for item in carrito if int(item["producto_id"]) != id]
    session.modified = True
    return redirect("/carrito")


# ─── Descuento / cupones ───────────────────────────────────────────────────────

@app.route("/aplicar_codigo", methods=["POST"])
def aplicar_codigo():
    codigo = request.form.get("codigo", "").strip().upper()
    if not codigo:
        session["mensaje_codigo"] = "invalido"
        return redirect("/carrito")
    resultado = None
    conn = cur = None
    conn = cur = None

    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """SELECT * FROM codigos_descuento
               WHERE UPPER(codigo)=%s AND activo=1
               AND (usos_maximos IS NULL OR usos_actuales < usos_maximos)""",
            (codigo,)
        )
        resultado = cur.fetchone()
        if resultado:
            # Guardar id para decrementar al confirmar el pedido
            session["descuento"]        = float(resultado["porcentaje"])
            session["codigo_aplicado"]  = codigo
            session["cupon_id"]         = resultado["id_codigo"]
            session["mensaje_codigo"]   = "aplicado"
        else:
            session["mensaje_codigo"] = "invalido"
    except Exception as e:
        logger.error(f"Error aplicando código: {e}")
        session["mensaje_codigo"] = "invalido"
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return redirect("/carrito")


@app.route("/quitar_descuento")
def quitar_descuento():
    session.pop("descuento", None)
    session.pop("codigo_aplicado", None)
    session.pop("mensaje_codigo", None)
    return redirect("/carrito")


# ─── Checkout / WhatsApp ───────────────────────────────────────────────────────

@app.route("/nombre_invitado")
def nombre_invitado():
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    except Exception:
        categorias = []
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return render_template("nombre_invitado.html", categorias=categorias)


@app.route("/guardar_nombre_invitado", methods=["POST"])
def guardar_nombre_invitado():
    nombre = request.form.get("nombre", "").strip()
    if not nombre:
        flash("Por favor ingresa tu nombre.", "error")
        return redirect("/nombre_invitado")
    return redirect(f"/pedido_whatsapp?nombre={nombre}")


@app.route("/confirmar_pedido")
def confirmar_pedido():
    if "carrito" not in session or not session["carrito"]:
        return redirect("/")

    productos, total = get_carrito_productos()
    descuento = float(session.get("descuento", 0))
    total     = float(total)
    total_final = round(total * (1 - descuento / 100), 2) if descuento > 0 else total

    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    except Exception:
        categorias = []
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return render_template(
        "confirmar_pedido.html",
        productos=productos,
        total=total,
        descuento=descuento,
        total_final=total_final,
        categorias=categorias
    )


@app.route("/pedido_whatsapp")
def pedido_whatsapp():
    if "carrito" not in session or not session["carrito"]:
        return redirect("/")

    if "usuario_id" not in session and not request.args.get("nombre"):
        return redirect("/nombre_invitado")

    carrito = session["carrito"]
    productos, total = get_carrito_productos()
    descuento = session.get("descuento", 0)
    usuario_id = session.get("usuario_id")
    nombre_cliente = request.args.get("nombre") or session.get("usuario_nombre")

    try:
        pedido_id = guardar_pedido(usuario_id, carrito, total, descuento, nombre_cliente)
    except Exception:
        flash("Hubo un error al procesar tu pedido. Intenta de nuevo.", "error")
        return redirect("/confirmar_pedido")

    # Construir mensaje WhatsApp
    lineas = [f"Hola, me gustaría confirmar el pedido #{pedido_id}%0A%0A"]
    for prod in productos:
        lineas.append(f"{prod['nombre']} x{prod['cantidad']} — ${prod['subtotal']}%0A")
    lineas.append("%0A")

    if descuento > 0:
        descuento_valor = round(total * descuento / 100, 2)
        total_final = round(total - descuento_valor, 2)
        lineas.append(f"Subtotal: ${total}%0A")
        lineas.append(f"Descuento ({descuento}%): -${descuento_valor}%0A")
        lineas.append(f"*Total: ${total_final}*")
    else:
        lineas.append(f"*Total: ${total}*")

    mensaje = "".join(lineas)
    url = f"https://wa.me/{WHATSAPP_PHONE}?text={mensaje}"

    session.pop("carrito", None)
    session.pop("descuento", None)
    session.pop("codigo_aplicado", None)

    return redirect(url)


# ─── Admin – decorador ─────────────────────────────────────────────────────────

@app.route("/admin")
def admin():
    if guard := admin_required():
        return guard
    return render_template("admin/dashboard.html")


# ─── Admin – Productos ─────────────────────────────────────────────────────────

@app.route("/admin/productos")
def admin_productos():
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT p.*, c.nombre as categoria_nombre FROM productos p LEFT JOIN categorias c ON c.id_categoria=p.id_categoria ORDER BY p.nombre")
        productos = cur.fetchall()
    except Exception as e:
        logger.error(f"Error admin productos: {e}")
        productos = []
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return render_template("admin/productos.html", productos=productos)


@app.route("/admin/productos/nuevo")
def nuevo_producto():
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return render_template("admin/nuevo_producto.html", categorias=categorias)


@app.route("/admin/productos/guardar", methods=["POST"])
def guardar_producto():
    if guard := admin_required():
        return guard

    nombre    = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    categoria = request.form.get("categoria")
    destacado = 1 if "destacado" in request.form else 0

    try:
        precio = float(request.form["precio"])
        stock  = int(request.form["stock"])
        assert precio >= 0 and stock >= 0
    except (ValueError, AssertionError):
        flash("Precio y stock deben ser números válidos.", "error")
        return redirect("/admin/productos/nuevo")

    imagenes_files = request.files.getlist("imagenes")
    imagenes_files = [f for f in imagenes_files if f and f.filename]

    if not imagenes_files:
        flash("Debes subir al menos una imagen.", "error")
        return redirect("/admin/productos/nuevo")

    filenames = []
    for img in imagenes_files:
        if not allowed_file(img.filename):
            flash(f"Tipo no permitido: {img.filename}", "error")
            return redirect("/admin/productos/nuevo")
        fn = secure_filename(img.filename)
        img.save(os.path.join(UPLOAD_FOLDER, fn))
        filenames.append(fn)

    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            "INSERT INTO productos (nombre,descripcion,precio,stock,id_categoria,imagen,destacado) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (nombre, descripcion, precio, stock, categoria, filenames[0], destacado)
        )
        producto_id = cur.lastrowid
        for i, fn in enumerate(filenames):
            cur.execute("INSERT INTO producto_imagenes (id_producto,imagen,orden) VALUES (%s,%s,%s)",
                        (producto_id, fn, i))
        conn.commit()
        flash("Producto creado correctamente.", "success")
    except Exception as e:
        logger.error(f"Error guardando producto: {e}")
        flash("Error al guardar el producto.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return redirect("/admin/productos")


@app.route("/admin/productos/editar/<int:id>")
def editar_producto(id):
    if guard := admin_required():
        return guard
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM productos WHERE id_producto=%s", (id,))
        prod = cur.fetchone()
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
        cur.execute("SELECT * FROM producto_imagenes WHERE id_producto=%s ORDER BY orden", (id,))
        imagenes = cur.fetchall()
        if not imagenes and prod and prod.get("imagen"):
            imagenes = [{"id": None, "imagen": prod["imagen"], "orden": 0}]
    except Exception as e:
        logger.error(f"Error editar producto {id}: {e}")
        prod, categorias, imagenes = None, [], []
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    if not prod:
        return redirect("/admin/productos")
    return render_template("admin/editar_producto.html", producto=prod, categorias=categorias, imagenes=imagenes)


@app.route("/admin/productos/actualizar/<int:id>", methods=["POST"])
def actualizar_producto(id):
    if guard := admin_required():
        return guard

    nombre     = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    categoria  = request.form.get("categoria")
    destacado  = 1 if "destacado" in request.form else 0
    eliminar_ids = request.form.getlist("eliminar_imagen")  # IDs a borrar

    try:
        precio = float(request.form["precio"])
        stock  = int(request.form["stock"])
        assert precio >= 0 and stock >= 0
    except (ValueError, AssertionError):
        flash("Precio y stock deben ser números válidos.", "error")
        return redirect(f"/admin/productos/editar/{id}")

    nuevas_imagenes = request.files.getlist("imagenes_nuevas")
    nuevas_imagenes = [f for f in nuevas_imagenes if f and f.filename]

    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)

        # Obtener imagen principal actual
        cur.execute("SELECT imagen FROM productos WHERE id_producto=%s", (id,))
        prod = cur.fetchone()
        cur = conn.cursor()

        # Eliminar imágenes seleccionadas
        for img_id in eliminar_ids:
            cur.execute("SELECT imagen FROM producto_imagenes WHERE id=%s AND id_producto=%s",
                        (img_id, id))
            row = cur.fetchone()
            if row:
                cur.execute("DELETE FROM producto_imagenes WHERE id=%s", (img_id,))

        # Subir nuevas imágenes
        for img in nuevas_imagenes:
            if not allowed_file(img.filename):
                continue
            fn = secure_filename(img.filename)
            img.save(os.path.join(UPLOAD_FOLDER, fn))
            cur.execute("INSERT INTO producto_imagenes (id_producto,imagen,orden) VALUES (%s,%s,99)",
                        (id, fn))

        # Actualizar imagen principal (primera en tabla si existe, sino la actual)
        cur.execute("SELECT imagen FROM producto_imagenes WHERE id_producto=%s ORDER BY orden LIMIT 1", (id,))
        primera = cur.fetchone()
        imagen_principal = primera["imagen"] if primera else (prod["imagen"] if prod else "")

        cur.execute(
            "UPDATE productos SET nombre=%s,descripcion=%s,precio=%s,stock=%s,id_categoria=%s,imagen=%s,destacado=%s WHERE id_producto=%s",
            (nombre, descripcion, precio, stock, categoria, imagen_principal, destacado, id)
        )
        conn.commit()
        flash("Producto actualizado.", "success")
    except Exception as e:
        logger.error(f"Error actualizando producto {id}: {e}")
        flash("Error al actualizar el producto.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    return redirect("/admin/productos")


@app.route("/admin/productos/eliminar/<int:id>")
def eliminar_producto(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM productos WHERE id_producto=%s", (id,))
        conn.commit()
        flash("Producto eliminado.", "success")
    except Exception as e:
        logger.error(f"Error eliminando producto {id}: {e}")
        flash("No se pudo eliminar el producto.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/productos")


# ─── Admin – Pedidos ───────────────────────────────────────────────────────────

@app.route("/admin/pedidos")
def admin_pedidos():
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        sql = """
        SELECT p.*, COALESCE(u.nombre, p.nombre_cliente) AS nombre
        FROM pedidos p
        LEFT JOIN usuarios u ON u.id_usuario = p.id_usuario
        WHERE p.estado=%s
        ORDER BY p.fecha DESC
        """
        cur.execute(sql, ("pendiente",))
        pendientes = cur.fetchall()
        cur.execute(sql, ("confirmado",))
        confirmados = cur.fetchall()
    except Exception as e:
        logger.error(f"Error admin pedidos: {e}")
        pendientes, confirmados = [], []
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return render_template("admin/pedidos.html", pendientes=pendientes, confirmados=confirmados)


@app.route("/admin/pedido/<int:id>")
def ver_pedido(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM pedidos WHERE id_pedido=%s", (id,))
        pedido = cur.fetchone()
        cur.execute(
            "SELECT pp.*, p.nombre FROM pedido_productos pp JOIN productos p ON p.id_producto=pp.id_producto WHERE pp.id_pedido=%s",
            (id,)
        )
        productos = cur.fetchall()
        cur.execute("SELECT * FROM productos ORDER BY nombre")
        productos_disponibles = cur.fetchall()
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    if not pedido:
        return redirect("/admin/pedidos")

    descuento = float(pedido["descuento"]) if pedido["descuento"] else 0
    for p in productos:
        subtotal = float(p["precio"]) * p["cantidad"]
        p["subtotal"] = round(subtotal * (1 - descuento / 100) if descuento > 0 else subtotal, 2)
        p["descuento"] = descuento

    return render_template("admin/pedido_detalle.html", pedido=pedido, productos=productos, productos_disponibles=productos_disponibles)


@app.route("/admin/pedido/confirmar/<int:id>")
def confirmar_pedido_admin(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE pedidos SET estado='confirmado' WHERE id_pedido=%s", (id,))
        conn.commit()
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/pedidos")


@app.route("/admin/pedido/eliminar/<int:id>")
def eliminar_pedido(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM pedido_productos WHERE id_pedido=%s", (id,))
        cur.execute("DELETE FROM pedidos WHERE id_pedido=%s", (id,))
        conn.commit()
    except Exception as e:
        logger.error(f"Error eliminando pedido {id}: {e}")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/pedidos")


@app.route("/admin/pedido/agregar_producto/<int:id>", methods=["POST"])
def agregar_producto_pedido(id):
    if guard := admin_required():
        return guard
    try:
        producto_id = int(request.form["producto_id"])
        cantidad = max(1, int(request.form.get("cantidad", 1)))
    except ValueError:
        return redirect(f"/admin/pedido/{id}")

    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM pedido_productos WHERE id_pedido=%s AND id_producto=%s", (id, producto_id))
        existente = cur.fetchone()

        if existente:
            cur.execute("UPDATE pedido_productos SET cantidad=%s WHERE id=%s", (existente["cantidad"] + cantidad, existente["id"]))
        else:
            cur.execute("SELECT precio FROM productos WHERE id_producto=%s", (producto_id,))
            prod = cur.fetchone()
            if prod:
                cur.execute(
                    "INSERT INTO pedido_productos (id_pedido,id_producto,cantidad,precio) VALUES (%s,%s,%s,%s)",
                    (id, producto_id, cantidad, prod["precio"])
                )
        conn.commit()
    except Exception as e:
        logger.error(f"Error agregando producto a pedido {id}: {e}")
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    recalcular_total_pedido(id)
    return redirect(f"/admin/pedido/{id}")


@app.route("/admin/pedido/eliminar_producto/<int:id>")
def eliminar_producto_pedido(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id_pedido FROM pedido_productos WHERE id_codigo=%s", (id,))
        row = cur.fetchone()
        pedido_id = row["id_pedido"] if row else None
        cur.execute("DELETE FROM pedido_productos WHERE id_codigo=%s", (id,))
        conn.commit()
    finally:
        if cur:  cur.close()
        if conn: conn.close()

    if pedido_id:
        recalcular_total_pedido(pedido_id)
        return redirect(f"/admin/pedido/{pedido_id}")
    return redirect("/admin/pedidos")


@app.route("/admin/pedido/descuento/<int:id>", methods=["POST"])
def actualizar_descuento_pedido(id):
    if guard := admin_required():
        return guard
    try:
        descuento = max(0, min(100, int(request.form["descuento"])))
    except ValueError:
        descuento = 0
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE pedidos SET descuento=%s WHERE id_pedido=%s", (descuento, id))
        conn.commit()
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    recalcular_total_pedido(id)
    return redirect(f"/admin/pedido/{id}")


@app.route("/admin/pedido/quitar_descuento/<int:id>")
def quitar_descuento_pedido(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE pedidos SET descuento=0 WHERE id_pedido=%s", (id,))
        conn.commit()
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    recalcular_total_pedido(id)
    return redirect(f"/admin/pedido/{id}")


# ─── Admin – Cupones ──────────────────────────────────────────────────────────

@app.route("/admin/cupones")
def admin_cupones():
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM codigos_descuento ORDER BY activo DESC, codigo")
        cupones = cur.fetchall()
    except Exception:
        cupones = []
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return render_template("admin/cupones.html", cupones=cupones)


@app.route("/admin/cupones/crear", methods=["POST"])
def crear_cupon():
    if guard := admin_required():
        return guard
    codigo = request.form.get("codigo", "").strip().upper()
    try:
        porcentaje = max(1, min(100, int(request.form["porcentaje"])))
    except ValueError:
        flash("Porcentaje inválido.", "error")
        return redirect("/admin/cupones")

    if not codigo:
        flash("El código no puede estar vacío.", "error")
        return redirect("/admin/cupones")

    try:
        usos_maximos_raw = request.form.get("usos_maximos", "").strip()
        usos_maximos = int(usos_maximos_raw) if usos_maximos_raw else None
        if usos_maximos is not None and usos_maximos < 1:
            usos_maximos = None
    except ValueError:
        usos_maximos = None

    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO codigos_descuento (codigo, porcentaje, activo, usos_maximos, usos_actuales) VALUES (%s,%s,1,%s,0)",
            (codigo, porcentaje, usos_maximos)
        )
        conn.commit()
        limite = f"(máx. {usos_maximos} usos)" if usos_maximos else "(usos ilimitados)"
        flash(f"Cupón '{codigo}' creado {limite}.", "success")
    except Exception as e:
        logger.error(f"Error creando cupón: {e}")
        flash("No se pudo crear el cupón (¿ya existe?).", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/cupones")


@app.route("/admin/cupones/toggle/<int:id>", methods=["GET","POST"])
def toggle_cupon(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE codigos_descuento SET activo = NOT activo WHERE id_codigo=%s", (id,))
        conn.commit()
    except Exception as e:
        logger.error(f"Error toggling cupón {id}: {e}")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/cupones")


@app.route("/admin/cupones/eliminar/<int:id>", methods=["GET","POST"])
def eliminar_cupon(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM codigos_descuento WHERE id_codigo=%s", (id,))
        conn.commit()
        flash("Cupón eliminado.", "success")
    except Exception as e:
        logger.error(f"Error eliminando cupón {id}: {e}")
        flash("No se pudo eliminar el cupón.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/cupones")




# ─── Página: Cómo funciona ─────────────────────────────────────────────────────

@app.route("/como-funciona")
def como_funciona():
    conn = cur = None
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
    except Exception:
        categorias = []
    finally:
        if cur: cur.close()
        if conn: conn.close()
    return render_template("como_funciona.html", categorias=categorias)


# ─── Reseñas ────────────────────────────────────────────────────────────────────

@app.route("/producto/<int:id>/resena", methods=["POST"])
def agregar_resena(id):
    if not session.get("usuario_id"):
        flash("Debes iniciar sesión para dejar una reseña.", "error")
        return redirect(f"/producto/{id}")
    try:
        calificacion = int(request.form.get("calificacion", 0))
        assert 1 <= calificacion <= 5
    except (ValueError, AssertionError):
        flash("Calificación inválida.", "error")
        return redirect(f"/producto/{id}")
    comentario = request.form.get("comentario", "").strip()[:500]
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute("""
            INSERT INTO resenas (id_producto, id_usuario, calificacion, comentario)
            VALUES (%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE calificacion=%s, comentario=%s
        """, (id, session["usuario_id"], calificacion, comentario, calificacion, comentario))
        conn.commit()
        flash("¡Gracias por tu reseña!", "success")
    except Exception as e:
        logger.error(f"Error guardando reseña: {e}")
        flash("No se pudo guardar la reseña.", "error")
    finally:
        if cur: cur.close()
        if conn: conn.close()
    return redirect(f"/producto/{id}")


# ─── Historial de pedidos ────────────────────────────────────────────────────────

@app.route("/mis-pedidos")
def mis_pedidos():
    if not session.get("usuario_id"):
        flash("Inicia sesión para ver tu historial.", "error")
        return redirect("/login")
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM categorias ORDER BY nombre")
        categorias = cur.fetchall()
        cur.execute("""
            SELECT p.*, GROUP_CONCAT(
                CONCAT(prod.nombre, ' x', pp.cantidad)
                ORDER BY pp.id_pedido_producto SEPARATOR ', '
            ) as resumen
            FROM pedidos p
            JOIN pedido_productos pp ON pp.id_pedido = p.id_pedido
            JOIN productos prod      ON prod.id_producto = pp.id_producto
            WHERE p.id_usuario = %s
            GROUP BY p.id_pedido
            ORDER BY p.id_pedido DESC
        """, (session["usuario_id"],))
        pedidos = cur.fetchall()
    except Exception as e:
        logger.error(f"Error historial pedidos: {e}")
        pedidos, categorias = [], []
    finally:
        if cur: cur.close()
        if conn: conn.close()
    return render_template("mis_pedidos.html", pedidos=pedidos, categorias=categorias)


# ─── Foto principal ─────────────────────────────────────────────────────────────

@app.route("/admin/productos/set_principal/<int:producto_id>/<int:imagen_id>")
def set_imagen_principal(producto_id, imagen_id):
    if guard := admin_required():
        return guard
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor(dictionary=True)
        # Obtener imagen seleccionada
        cur.execute("SELECT imagen FROM producto_imagenes WHERE id=%s AND id_producto=%s",
                    (imagen_id, producto_id))
        row = cur.fetchone()
        if row:
            cur = conn.cursor()
            cur.execute("UPDATE producto_imagenes SET es_principal=0 WHERE id_producto=%s", (producto_id,))
            cur.execute("UPDATE producto_imagenes SET es_principal=1 WHERE id=%s", (imagen_id,))
            cur.execute("UPDATE productos SET imagen=%s WHERE id_producto=%s",
                        (row["imagen"], producto_id))
            conn.commit()
            flash("Foto principal actualizada.", "success")
        else:
            flash("Imagen no encontrada.", "error")
    except Exception as e:
        logger.error(f"Error set_principal: {e}")
        flash("Error al actualizar la foto principal.", "error")
    finally:
        if cur: cur.close()
        if conn: conn.close()
    return redirect(f"/admin/productos/editar/{producto_id}")


# ─── Admin – Categorías ───────────────────────────────────────────────────────

@app.route("/admin/categorias")
def admin_categorias():
    if guard := admin_required():
        return guard
    conn = cur = None
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT c.*, COUNT(p.id_producto) as total_productos
            FROM categorias c
            LEFT JOIN productos p ON p.id_categoria = c.id_categoria
            GROUP BY c.id_categoria
            ORDER BY c.nombre
        """)
        categorias = cur.fetchall()
    except Exception as e:
        logger.error(f"Error admin categorias: {e}")
        categorias = []
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return render_template("admin/categorias.html", categorias=categorias)


@app.route("/admin/categorias/crear", methods=["POST"])
def crear_categoria():
    if guard := admin_required():
        return guard
    nombre = request.form.get("nombre", "").strip()
    if not nombre:
        flash("El nombre no puede estar vacío.", "error")
        return redirect("/admin/categorias")
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO categorias (nombre) VALUES (%s)", (nombre,))
        conn.commit()
        flash(f"Categoría '{nombre}' creada.", "success")
    except Exception as e:
        logger.error(f"Error creando categoría: {e}")
        flash("No se pudo crear la categoría.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/categorias")


@app.route("/admin/categorias/editar/<int:id>", methods=["POST"])
def editar_categoria(id):
    if guard := admin_required():
        return guard
    nombre = request.form.get("nombre", "").strip()
    if not nombre:
        flash("El nombre no puede estar vacío.", "error")
        return redirect("/admin/categorias")
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE categorias SET nombre=%s WHERE id_categoria=%s", (nombre, id))
        conn.commit()
        flash("Categoría actualizada.", "success")
    except Exception as e:
        logger.error(f"Error editando categoría {id}: {e}")
        flash("No se pudo actualizar la categoría.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/categorias")


@app.route("/admin/categorias/eliminar/<int:id>")
def eliminar_categoria(id):
    if guard := admin_required():
        return guard
    conn = cur = None

    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT COUNT(*) as total FROM productos WHERE id_categoria=%s", (id,))
        row = cur.fetchone()
        if row["total"] > 0:
            flash(f"No se puede eliminar: tiene {row['total']} producto(s). Reasígnalos primero.", "error")
            cur.close()
            conn.close()
            return redirect("/admin/categorias")
        cur.execute("DELETE FROM categorias WHERE id_categoria=%s", (id,))
        conn.commit()
        flash("Categoría eliminada.", "success")
    except Exception as e:
        logger.error(f"Error eliminando categoría {id}: {e}")
        flash("No se pudo eliminar la categoría.", "error")
    finally:
        if cur:  cur.close()
        if conn: conn.close()
    return redirect("/admin/categorias")


# ─── API helpers ──────────────────────────────────────────────────────────────

@app.route("/api/carrito_count")
def carrito_count():
    from flask import jsonify
    count = len(session.get("carrito", []))
    return jsonify({"count": count})


# ─── Auth / Logout ─────────────────────────────────────────────────────────────

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ─── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
