-- Ejecuta este script UNA VEZ en tu base de datos MySQL
-- para agregar soporte de múltiples imágenes por producto

CREATE TABLE IF NOT EXISTS producto_imagenes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_producto INT NOT NULL,
    imagen VARCHAR(255) NOT NULL,
    orden INT DEFAULT 0,
    FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE CASCADE
);

-- Migrar imágenes existentes a la nueva tabla
INSERT INTO producto_imagenes (id_producto, imagen, orden)
SELECT id_producto, imagen, 0
FROM productos
WHERE imagen IS NOT NULL AND imagen != ''
ON DUPLICATE KEY UPDATE id = id;
