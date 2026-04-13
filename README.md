# Joyería WhatsApp Store — Versión Mejorada

## Cambios principales

### 🔒 Seguridad
- **Secret key** ahora se lee desde variables de entorno (`.env`)
- **Contraseñas** validadas: longitud mínima de 6 caracteres
- **Validación de archivos**: tipos permitidos (JPG/PNG/GIF/WebP) y tamaño máximo (5 MB)
- **Validación de formularios**: precios, stock y descuentos validados en servidor
- **Errores de login** ya no revelan si el correo existe (mensaje genérico)
- **Teléfono de WhatsApp** configurable desde `.env`

### 🐛 Bugs corregidos
- **Ruta duplicada** `/admin/productos/guardar` → eliminada `guardar_producto_admin`
- **`recalcular_total_pedido`** definida dos veces → ahora solo una, correcta
- **Login** ya no falla si el usuario no existe (evita `NoneType` error)
- **`get_carrito_productos`** extraída como helper para eliminar código repetido
- **Manejo de errores** con `try/except` en todas las operaciones de BD

### ⚡ Rendimiento
- **Connection pooling** en `database/db.py` con `MySQLConnectionPool`
- **Lazy loading** de imágenes en todas las páginas de productos
- Consultas de búsqueda también buscan en `descripcion`

### ✨ Funcionalidades nuevas
- **Panel de cupones completo**: crear, activar/desactivar y eliminar desde el admin
- **Mensajes flash** en toda la app (éxito/error) usando `flask.flash`
- **Indicador de stock** en página de producto (en stock / agotado)
- **Categoría actual** mostrada en página de categoría
- **Nombre de categoría** visible en tabla de productos admin
- **Validación de nombre vacío** en formulario de invitado

### 🎨 Diseño / UI
- **Nuevo sistema de colores** con CSS variables (`--primary`, `--accent` dorado, etc.)
- **Header sticky** con barra de búsqueda estilizada y contador de carrito actualizado
- **Tarjetas de producto** con imagen más grande, precio dorado y hover suave
- **Página de producto** en layout de 2 columnas (imagen + detalles)
- **Carrito** con diseño de 2 columnas (items + sidebar resumen)
- **Páginas admin** con tablas con hover, badges de estado (verde/rojo) y acciones claras
- **Responsive** mejorado para móvil y tablet
- **Mensajes toast** con animación y auto-ocultamiento

## Configuración

1. Copia `.env.example` a `.env` y configura tus valores:
```
SECRET_KEY=una_clave_muy_larga_y_aleatoria
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=tu_password
DB_NAME=joyeria_db
DB_PORT=3307
WHATSAPP_PHONE=5217297681449
```

2. Instala dependencias:
```bash
pip install -r requirements.txt
```

3. Ejecuta la aplicación:
```bash
python app.py
```
