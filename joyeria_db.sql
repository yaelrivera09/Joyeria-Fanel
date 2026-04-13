-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1:3307
-- Tiempo de generación: 07-03-2026 a las 01:50:52
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `joyeria_db`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `carrito`
--

CREATE TABLE `carrito` (
  `id_carrito` int(11) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `fecha_creacion` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `carrito_items`
--

CREATE TABLE `carrito_items` (
  `id_item` int(11) NOT NULL,
  `id_carrito` int(11) DEFAULT NULL,
  `id_producto` int(11) DEFAULT NULL,
  `cantidad` int(11) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `categorias`
--

CREATE TABLE `categorias` (
  `id_categoria` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `categorias`
--

INSERT INTO `categorias` (`id_categoria`, `nombre`) VALUES
(1, 'Pulseras'),
(2, 'Collares'),
(3, 'Anillos'),
(4, 'Aretes'),
(5, 'Accesorios');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `codigos_descuento`
--

CREATE TABLE `codigos_descuento` (
  `id_codigo` int(11) NOT NULL,
  `codigo` varchar(50) NOT NULL,
  `porcentaje` int(11) NOT NULL,
  `tipo` enum('nuevo_usuario','socio') DEFAULT NULL,
  `activo` tinyint(1) DEFAULT 1,
  `fecha_creacion` datetime DEFAULT current_timestamp(),
  `usos_maximos` int(11) DEFAULT NULL COMMENT 'NULL = ilimitado',
  `usos_actuales` int(11) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `codigos_descuento`
--

INSERT INTO `codigos_descuento` (`id_codigo`, `codigo`, `porcentaje`, `tipo`, `activo`, `fecha_creacion`, `usos_maximos`, `usos_actuales`) VALUES
(1, 'YAEL15', 15, NULL, 1, '2026-02-26 00:02:19', NULL, 0),
(2, 'ANA15', 20, NULL, 1, '2026-03-05 21:12:25', NULL, 0),
(3, '7YCNZL', 10, NULL, 1, '2026-03-06 00:17:01', 1, 0),
(4, '795NOJ', 10, NULL, 1, '2026-03-06 00:20:41', 1, 0),
(5, 'LWOUCP', 10, NULL, 1, '2026-03-06 00:21:40', 1, 0),
(6, 'O048LR', 10, NULL, 1, '2026-03-06 00:26:29', 1, 0),
(7, 'ALTE3N', 10, NULL, 1, '2026-03-06 00:32:02', 1, 0);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedidos`
--

CREATE TABLE `pedidos` (
  `id_pedido` int(11) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `total` decimal(10,2) DEFAULT NULL,
  `descuento` int(11) DEFAULT NULL,
  `estado` varchar(20) DEFAULT 'pendiente',
  `fecha` datetime DEFAULT current_timestamp(),
  `nombre_cliente` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `pedidos`
--

INSERT INTO `pedidos` (`id_pedido`, `id_usuario`, `total`, `descuento`, `estado`, `fecha`, `nombre_cliente`) VALUES
(1, 1, 200.00, 0, 'confirmado', '2026-02-26 01:30:15', NULL),
(2, 2, 3120.00, 0, 'confirmado', '2026-02-26 01:32:12', NULL),
(3, NULL, 1500.00, 0, 'confirmado', '2026-02-26 01:57:28', NULL),
(4, 1, 666.00, 0, 'confirmado', '2026-02-26 02:41:51', NULL),
(5, NULL, 90.00, 15, 'confirmado', '2026-02-26 11:17:14', NULL),
(6, NULL, 1500.00, 0, 'pendiente', '2026-02-26 11:20:10', NULL),
(7, NULL, 200.00, 15, 'pendiente', '2026-02-26 11:20:27', NULL),
(8, NULL, 1521.50, 15, 'pendiente', '2026-02-26 11:35:22', NULL),
(9, 3, 566.10, 15, 'pendiente', '2026-02-26 11:54:38', NULL),
(10, 3, 200.00, 0, 'pendiente', '2026-02-26 12:43:12', NULL),
(11, 3, 1500.00, 0, 'pendiente', '2026-02-26 13:01:28', NULL),
(12, NULL, 1500.00, 0, 'confirmado', '2026-02-26 13:07:27', 'Prueba Nombre'),
(13, NULL, 6660.00, 0, 'pendiente', '2026-02-26 13:13:30', 'Prueba Nombre'),
(14, NULL, 200.00, 0, 'pendiente', '2026-02-26 13:13:48', 'Prueba Nombre'),
(15, NULL, 1500.00, 0, 'pendiente', '2026-02-26 13:18:23', 'Prueba 2'),
(16, NULL, 666.00, 0, 'confirmado', '2026-02-26 13:18:45', 'Prueba 3'),
(17, NULL, 120.00, 0, 'pendiente', '2026-03-05 21:08:31', 'Jonathan Rivera'),
(18, 5, 1500.00, 0, 'pendiente', '2026-03-05 21:13:10', 'Jonathan Rivera'),
(19, 4, 2366.00, 0, 'confirmado', '2026-03-05 21:13:25', 'Ana Becerril'),
(20, 5, 5472.00, 0, 'pendiente', '2026-03-05 21:15:43', 'Jonathan Rivera'),
(21, 2, 170.00, 15, 'pendiente', '2026-03-05 23:28:47', 'Admin Yael'),
(22, 2, 160.00, 20, 'pendiente', '2026-03-05 23:49:46', 'Admin Yael');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedido_productos`
--

CREATE TABLE `pedido_productos` (
  `id` int(11) NOT NULL,
  `id_pedido` int(11) DEFAULT NULL,
  `id_producto` int(11) DEFAULT NULL,
  `cantidad` int(11) DEFAULT NULL,
  `precio` decimal(10,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `pedido_productos`
--

INSERT INTO `pedido_productos` (`id`, `id_pedido`, `id_producto`, `cantidad`, `precio`) VALUES
(1, 1, 2, 1, 200.00),
(2, 2, 1, 1, 1500.00),
(3, 2, 1, 1, 1500.00),
(11, 2, 3, 1, 120.00),
(12, 3, 1, 1, 1500.00),
(13, 4, 5, 1, 666.00),
(15, 5, 4, 1, 90.00),
(16, 6, 1, 1, 1500.00),
(17, 7, 2, 1, 200.00),
(18, 8, 1, 1, 1500.00),
(19, 8, 4, 1, 90.00),
(20, 8, 2, 1, 200.00),
(21, 9, 5, 1, 666.00),
(22, 10, 2, 1, 200.00),
(23, 11, 1, 1, 1500.00),
(24, 12, 1, 1, 1500.00),
(25, 13, 5, 10, 666.00),
(26, 14, 2, 1, 200.00),
(27, 15, 1, 1, 1500.00),
(28, 16, 5, 1, 666.00),
(29, 17, 3, 1, 120.00),
(30, 18, 1, 1, 1500.00),
(31, 19, 1, 1, 1500.00),
(32, 19, 2, 1, 200.00),
(33, 19, 5, 1, 666.00),
(34, 20, 1, 2, 1500.00),
(35, 20, 2, 3, 200.00),
(36, 20, 5, 2, 666.00),
(37, 20, 3, 3, 120.00),
(38, 20, 4, 2, 90.00),
(39, 21, 8, 1, 200.00),
(40, 22, 2, 1, 200.00);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `productos`
--

CREATE TABLE `productos` (
  `id_producto` int(11) NOT NULL,
  `nombre` varchar(150) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `precio` decimal(10,2) NOT NULL,
  `imagen` varchar(255) DEFAULT NULL,
  `id_categoria` int(11) DEFAULT NULL,
  `stock` int(11) DEFAULT 0,
  `destacado` tinyint(1) DEFAULT 0,
  `activo` tinyint(1) DEFAULT 1,
  `fecha_creacion` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `productos`
--

INSERT INTO `productos` (`id_producto`, `nombre`, `descripcion`, `precio`, `imagen`, `id_categoria`, `stock`, `destacado`, `activo`, `fecha_creacion`) VALUES
(1, 'Pulsera Luna', 'Pulsera plateada con dije de luna (editado)\r\n', 1500.00, 'pulsera1.jpg', 1, 100, 1, 1, '2026-02-25 22:18:42'),
(2, 'Collar Corazon', 'Collar dorado con dije de corazon', 200.00, 'collar1.jpg', 2, 8, 1, 1, '2026-02-25 22:18:42'),
(4, 'Aretes Brillo', 'Aretes pequeños brillantes', 90.00, 'aretes1.jpg', 4, 20, 0, 1, '2026-02-25 22:18:42'),
(5, 'Prueba Pulsera', 'Esta es una prueba', 666.00, 'prueba_pulsera.jpg', 2, 1000, 1, 1, '2026-02-26 01:13:57'),
(12, 'prueba collar ojos', 'collar ojos', 240.00, 'Collar_ojos_modelo_2.jpg', 2, 100, 0, 1, '2026-03-05 23:48:16'),
(13, 'Reloj', 'Reloj', 59999.00, 'IMG_1664.png', 5, 100, 0, 1, '2026-03-06 01:09:20');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `producto_imagenes`
--

CREATE TABLE `producto_imagenes` (
  `id` int(11) NOT NULL,
  `id_producto` int(11) NOT NULL,
  `imagen` varchar(255) NOT NULL,
  `orden` int(11) DEFAULT 0,
  `es_principal` tinyint(1) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `producto_imagenes`
--

INSERT INTO `producto_imagenes` (`id`, `id_producto`, `imagen`, `orden`, `es_principal`) VALUES
(1, 1, 'pulsera1.jpg', 0, 1),
(2, 2, 'collar1.jpg', 0, 1),
(4, 4, 'aretes1.jpg', 0, 1),
(5, 5, 'prueba_pulsera.jpg', 0, 1),
(29, 12, 'Collar_ojos_modelo_2.jpg', 0, 1),
(30, 12, 'Collar_ojos_modelo1.png', 1, 0),
(31, 12, 'collar_ojos.png', 2, 0);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `resenas`
--

CREATE TABLE `resenas` (
  `id` int(11) NOT NULL,
  `id_producto` int(11) NOT NULL,
  `id_usuario` int(11) NOT NULL,
  `calificacion` tinyint(4) NOT NULL CHECK (`calificacion` between 1 and 5),
  `comentario` text DEFAULT NULL,
  `fecha` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id_usuario` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `email` varchar(150) NOT NULL,
  `password` varchar(255) NOT NULL,
  `rol` enum('user','admin') DEFAULT 'user',
  `verificado` tinyint(1) DEFAULT 0,
  `codigo_verificacion` varchar(255) DEFAULT NULL,
  `fecha_registro` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id_usuario`, `nombre`, `email`, `password`, `rol`, `verificado`, `codigo_verificacion`, `fecha_registro`) VALUES
(1, 'Yael', 'yaelflako@gmail.com', '$2b$12$3EgDrrYPsLX4n2JY6azbfeHa88sRnCImC8efe9LW81B3yxUcPzNGW', 'user', 0, NULL, '2026-02-25 20:52:56'),
(2, 'Admin Yael', 'yaelrivera.0908@gmail.com', '$2b$12$kqpXT1V2jHZ22vnbDPHLDORePTGLTCmj7FqcxC54T0mhp.b8.AJ7S', 'admin', 0, NULL, '2026-02-26 00:42:00'),
(3, 'Ana', 'ana_mbs@hotmail.es', '$2b$12$DFyZ48G1wwW.qsuZCyUiyuuKmYMcLHKvLTwvOHwwz.bScSMioM.He', 'user', 0, NULL, '2026-02-26 11:53:00'),
(4, 'Ana Becerril', 'anna.mabese@gmail.com', '$2b$12$fvB7DigghkMLcQdaXYR1FOyq9T/Bt8vXeZ1ENQeEe6z3peFkUDcHC', 'user', 0, NULL, '2026-03-05 21:10:07'),
(5, 'Jonathan Rivera', 'jonathanrg06@gmail.com', '$2b$12$G.NPJh1hrBokcoXnEpLNAu0n0pmknoIHy3WjG5nt1POmrlx2Xb.cS', 'user', 0, NULL, '2026-03-05 21:12:18'),
(11, 'Yayo R', 'yaelflako@hotmail.com', '$2b$12$19YYR9qJO0q/My0IHTrGNe6TLbTMwjEMo7gek2XEVU3oXQSKNsj3q', 'user', 0, NULL, '2026-03-06 00:32:02');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuario_codigos`
--

CREATE TABLE `usuario_codigos` (
  `id` int(11) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `id_codigo` int(11) DEFAULT NULL,
  `usado` tinyint(1) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `carrito`
--
ALTER TABLE `carrito`
  ADD PRIMARY KEY (`id_carrito`),
  ADD KEY `id_usuario` (`id_usuario`);

--
-- Indices de la tabla `carrito_items`
--
ALTER TABLE `carrito_items`
  ADD PRIMARY KEY (`id_item`),
  ADD KEY `id_carrito` (`id_carrito`),
  ADD KEY `id_producto` (`id_producto`);

--
-- Indices de la tabla `categorias`
--
ALTER TABLE `categorias`
  ADD PRIMARY KEY (`id_categoria`);

--
-- Indices de la tabla `codigos_descuento`
--
ALTER TABLE `codigos_descuento`
  ADD PRIMARY KEY (`id_codigo`),
  ADD UNIQUE KEY `codigo` (`codigo`);

--
-- Indices de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  ADD PRIMARY KEY (`id_pedido`);

--
-- Indices de la tabla `pedido_productos`
--
ALTER TABLE `pedido_productos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `productos`
--
ALTER TABLE `productos`
  ADD PRIMARY KEY (`id_producto`),
  ADD KEY `id_categoria` (`id_categoria`);

--
-- Indices de la tabla `producto_imagenes`
--
ALTER TABLE `producto_imagenes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `id_producto` (`id_producto`);

--
-- Indices de la tabla `resenas`
--
ALTER TABLE `resenas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unica_resena` (`id_producto`,`id_usuario`),
  ADD KEY `id_usuario` (`id_usuario`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id_usuario`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indices de la tabla `usuario_codigos`
--
ALTER TABLE `usuario_codigos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `id_usuario` (`id_usuario`),
  ADD KEY `id_codigo` (`id_codigo`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `carrito`
--
ALTER TABLE `carrito`
  MODIFY `id_carrito` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `carrito_items`
--
ALTER TABLE `carrito_items`
  MODIFY `id_item` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `categorias`
--
ALTER TABLE `categorias`
  MODIFY `id_categoria` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `codigos_descuento`
--
ALTER TABLE `codigos_descuento`
  MODIFY `id_codigo` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `pedidos`
--
ALTER TABLE `pedidos`
  MODIFY `id_pedido` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- AUTO_INCREMENT de la tabla `pedido_productos`
--
ALTER TABLE `pedido_productos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=41;

--
-- AUTO_INCREMENT de la tabla `productos`
--
ALTER TABLE `productos`
  MODIFY `id_producto` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `producto_imagenes`
--
ALTER TABLE `producto_imagenes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=34;

--
-- AUTO_INCREMENT de la tabla `resenas`
--
ALTER TABLE `resenas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id_usuario` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT de la tabla `usuario_codigos`
--
ALTER TABLE `usuario_codigos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `carrito`
--
ALTER TABLE `carrito`
  ADD CONSTRAINT `carrito_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`);

--
-- Filtros para la tabla `carrito_items`
--
ALTER TABLE `carrito_items`
  ADD CONSTRAINT `carrito_items_ibfk_1` FOREIGN KEY (`id_carrito`) REFERENCES `carrito` (`id_carrito`),
  ADD CONSTRAINT `carrito_items_ibfk_2` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`);

--
-- Filtros para la tabla `productos`
--
ALTER TABLE `productos`
  ADD CONSTRAINT `productos_ibfk_1` FOREIGN KEY (`id_categoria`) REFERENCES `categorias` (`id_categoria`);

--
-- Filtros para la tabla `producto_imagenes`
--
ALTER TABLE `producto_imagenes`
  ADD CONSTRAINT `producto_imagenes_ibfk_1` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE CASCADE;

--
-- Filtros para la tabla `resenas`
--
ALTER TABLE `resenas`
  ADD CONSTRAINT `resenas_ibfk_1` FOREIGN KEY (`id_producto`) REFERENCES `productos` (`id_producto`) ON DELETE CASCADE,
  ADD CONSTRAINT `resenas_ibfk_2` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`) ON DELETE CASCADE;

--
-- Filtros para la tabla `usuario_codigos`
--
ALTER TABLE `usuario_codigos`
  ADD CONSTRAINT `usuario_codigos_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id_usuario`),
  ADD CONSTRAINT `usuario_codigos_ibfk_2` FOREIGN KEY (`id_codigo`) REFERENCES `codigos_descuento` (`id_codigo`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
