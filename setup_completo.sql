-- ══════════════════════════════════════════════════════
-- SETUP COMPLETO — Ejecuta este script UNA VEZ
-- ══════════════════════════════════════════════════════

SET FOREIGN_KEY_CHECKS = 0;

-- Categorías
CREATE TABLE IF NOT EXISTS categorias (
  id_categoria INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL
);

-- Usuarios
CREATE TABLE IF NOT EXISTS usuarios (
  id_usuario INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  email VARCHAR(150) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  rol ENUM('admin','cliente') DEFAULT 'cliente',
  fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Productos
CREATE TABLE IF NOT EXISTS productos (
  id_producto INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(150) NOT NULL,
  descripcion TEXT,
  precio DECIMAL(10,2) NOT NULL DEFAULT 0,
  stock INT NOT NULL DEFAULT 0,
  imagen VARCHAR(255),
  id_categoria INT,
  destacado TINYINT(1) DEFAULT 0,
  FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria) ON DELETE SET NULL
);

-- Imágenes adicionales de producto
CREATE TABLE IF NOT EXISTS producto_imagenes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_producto INT NOT NULL,
  imagen VARCHAR(255) NOT NULL,
  orden INT DEFAULT 0,
  es_principal TINYINT(1) DEFAULT 0,
  FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE CASCADE
);

-- Códigos de descuento
CREATE TABLE IF NOT EXISTS codigos_descuento (
  id_codigo INT AUTO_INCREMENT PRIMARY KEY,
  codigo VARCHAR(50) NOT NULL UNIQUE,
  porcentaje INT NOT NULL DEFAULT 10,
  activo TINYINT(1) DEFAULT 1,
  usos_maximos INT DEFAULT NULL,
  usos_actuales INT DEFAULT 0
);

-- Pedidos
CREATE TABLE IF NOT EXISTS pedidos (
  id_pedido INT AUTO_INCREMENT PRIMARY KEY,
  id_usuario INT,
  nombre_cliente VARCHAR(100),
  total DECIMAL(10,2) NOT NULL DEFAULT 0,
  descuento INT DEFAULT 0,
  estado ENUM('pendiente','confirmado','cancelado') DEFAULT 'pendiente',
  fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE SET NULL
);

-- Productos del pedido
CREATE TABLE IF NOT EXISTS pedido_productos (
  id_pedido_producto INT AUTO_INCREMENT PRIMARY KEY,
  id_pedido INT NOT NULL,
  id_producto INT NOT NULL,
  cantidad INT NOT NULL DEFAULT 1,
  precio DECIMAL(10,2) NOT NULL DEFAULT 0,
  FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
  FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE CASCADE
);

-- Reseñas
CREATE TABLE IF NOT EXISTS resenas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_producto INT NOT NULL,
  id_usuario INT NOT NULL,
  calificacion TINYINT NOT NULL,
  comentario TEXT,
  fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY unica_resena (id_producto, id_usuario),
  FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE CASCADE,
  FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

SET FOREIGN_KEY_CHECKS = 1;

-- Usuario admin por defecto (contraseña: admin123)
INSERT IGNORE INTO usuarios (nombre, email, password, rol)
VALUES ('Admin', 'admin@joyeriafanel.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/oJQJ5pFGu', 'admin');

SELECT 'Setup completo exitoso' AS resultado;
