-- ══════════════════════════════════════════════════════
-- MIGRACIÓN v2 — Ejecuta este script UNA VEZ en MySQL
-- ══════════════════════════════════════════════════════

-- 1. Agregar columnas de usos a cupones
ALTER TABLE codigos_descuento
  ADD COLUMN IF NOT EXISTS usos_maximos INT DEFAULT NULL COMMENT 'NULL = ilimitado',
  ADD COLUMN IF NOT EXISTS usos_actuales INT DEFAULT 0;

-- 2. Imagen principal en producto_imagenes
ALTER TABLE producto_imagenes
  ADD COLUMN IF NOT EXISTS es_principal TINYINT(1) DEFAULT 0;

-- 3. Tabla para historial de pedidos (relaciona usuario con pedido)
-- (la tabla pedidos ya tiene id_usuario, solo verificamos)

-- 4. Tabla reseñas
CREATE TABLE IF NOT EXISTS resenas (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  id_producto INT NOT NULL,
  id_usuario  INT NOT NULL,
  calificacion TINYINT NOT NULL CHECK (calificacion BETWEEN 1 AND 5),
  comentario  TEXT,
  fecha       DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE CASCADE,
  FOREIGN KEY (id_usuario)  REFERENCES usuarios(id_usuario)   ON DELETE CASCADE,
  UNIQUE KEY unica_resena (id_producto, id_usuario)
);

-- Asegurar que la primera imagen de cada producto sea principal
UPDATE producto_imagenes pi
JOIN (
  SELECT MIN(id) as min_id, id_producto FROM producto_imagenes GROUP BY id_producto
) t ON pi.id = t.min_id
SET pi.es_principal = 1;
