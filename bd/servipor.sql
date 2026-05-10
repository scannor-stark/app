-- phpMyAdmin SQL Dump
-- version 4.8.4
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 10-02-2026 a las 00:34:41
-- Versión del servidor: 10.1.37-MariaDB
-- Versión de PHP: 7.1.25

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET AUTOCOMMIT = 0;
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `servipor2022(4)_db`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `buques`
--

CREATE TABLE `buques` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `IMO` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `buques`
--

INSERT INTO `buques` (`id`, `nombre`, `IMO`) VALUES
(1, 'FRAGATA SIMON BOLIVAR', '9619907'),
(2, 'CMA CGM WHITE', '9756092'),
(3, 'LIN HAI 6', '9238210'),
(4, 'ITHACA PATIENCE', '9550199'),
(5, 'KAMBOS', '9674799'),
(6, 'PUNA', '9546784');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `estado_pago`
--

CREATE TABLE `estado_pago` (
  `id` int(11) NOT NULL,
  `nombre_estado` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `descripcion` mediumtext COLLATE utf8mb4_unicode_ci NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `estado_pago`
--

INSERT INTO `estado_pago` (`id`, `nombre_estado`, `descripcion`) VALUES
(1, 'Exitoso', 'El pago fue realizado y procesado de manera exitosa'),
(2, 'Pendiente', 'El pago del servicio no ha sido realizado'),
(3, 'Fallido', 'El pago del servicio se ha realizado de manera fallida'),
(4, 'Cancelado', 'el pago del servicio ha sido cancelado');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `facturas`
--

CREATE TABLE `facturas` (
  `id` int(11) NOT NULL,
  `Transaccion_servicio_id` int(11) NOT NULL,
  `tasa` decimal(10,2) NOT NULL,
  `Nro_factura` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `fecha_emision` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `facturas`
--

INSERT INTO `facturas` (`id`, `Transaccion_servicio_id`, `tasa`, `Nro_factura`, `fecha_emision`) VALUES
(1, 1, '98.00', '00000001', '2026-02-09 23:10:36'),
(2, 2, '300.00', '00000002', '2026-02-09 23:10:10'),
(3, 3, '365.00', '00000003', '2026-02-09 23:10:10'),
(4, 4, '371.00', '00000004', '2026-02-09 23:10:10'),
(5, 5, '375.00', '00000005', '2026-02-09 23:10:10'),
(6, 6, '381.00', '00000006', '2026-02-09 23:10:10');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `navieras`
--

CREATE TABLE `navieras` (
  `id` int(11) NOT NULL,
  `rif` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'RIF de la agencia naviera',
  `nombre_juridico` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Nombre legal o razón social de la agencia',
  `nombre_comercial` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Nombre comercial si es diferente al jurídico',
  `direccion_fiscal` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Dirección fiscal de la agencia',
  `email_contacto` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Correo electrónico de contacto principal',
  `persona_contacto` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Nombre de la persona de contacto en la agencia',
  `Telefono` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'telefono de la agencia',
  `fecha_registro` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de registro de la agencia',
  `ultima_actualizacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Timestamp de la última actualización'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `navieras`
--

INSERT INTO `navieras` (`id`, `rif`, `nombre_juridico`, `nombre_comercial`, `direccion_fiscal`, `email_contacto`, `persona_contacto`, `Telefono`, `fecha_registro`, `ultima_actualizacion`) VALUES
(1, 'J-98765432-1', 'Ocean Líneas C.A.', 'OCEAN SHIPPING', 'Av. Libertador, Edif. Sol, Caracas', 'contacto@ocean.com', 'Maria Fernández', '04121234567', '2025-05-31 20:57:39', '2026-02-09 21:51:41'),
(2, ' J-40781834-1', 'Agencia Maritima Transkiven, C.A.', 'TRANSKIVEN', 'Calle Puerto Cabello, cruce con calle Salon, Centro Comercial Las Valentinas, piso 3, Oficina 3-01. Puerto Cabello, Edo. Carabobo.', 'operacionespbl@agenciamaritimatranskiven.com', 'Jose Cabrices', '+58 (0242) 362 1945', '2026-02-09 21:06:22', '2026-02-09 21:51:18'),
(3, 'J-400213932', 'Agencias Maritimas\r\nUnidas UNIMAR C.A.', 'UNIMAR ', 'Av. Bolívar, Edificio Marturet, piso 1, oficina #2, Puerto Cabello, Edo. Carabobo, Venezuela.', 'operations@unimaragency.com', 'Nelly Perez', '+58 (412) 3326008', '2026-02-09 21:31:07', '2026-02-09 21:43:25'),
(4, 'J-30668797-1', 'Logistica Maritima Logimar C.A', 'LOGIMAR', 'Calle Puerto Cabello Cruce Con Calle Salom CC Las Valentinas Nivel 2 Of 2-12 Y 2-13 Sector Muelle Puerto Cabello. Edo. Carabobo, Venezuela.', 'info@logimarca.com', 'Osvaldo Silva', '+58 2424016200', '2026-02-09 21:31:07', '2026-02-09 21:41:44'),
(5, 'G-20000452-5', 'Servicio Desconcentrado Oficina Coordinadora de Apoyo Marítimo de la Armada (OCAMAR)', 'OCAMAR', 'Puerto de OCAMAR, Vía Base Naval «CA. Agustín Armario», Puerto Cabello, Edo. Carabobo.', 'atencionalcliente@ocamar.com.ve', 'Vicealmirante José Gregorio Carrión Rojas', '+58 424-185-0783 ', '2026-02-09 21:50:26', '2026-02-09 21:57:43');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `operaciones`
--

CREATE TABLE `operaciones` (
  `id` int(11) NOT NULL COMMENT 'identificador de la tabla ',
  `terminal_id` int(11) NOT NULL COMMENT 'conexion a la tabla terminal_portuario',
  `buque_id` int(11) NOT NULL COMMENT 'id de cada buque que se atiende ',
  `agencia_id` int(11) NOT NULL COMMENT 'id de la agencia a la que pertenece la operacion ',
  `Voy` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `Estatus` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `operaciones`
--

INSERT INTO `operaciones` (`id`, `terminal_id`, `buque_id`, `agencia_id`, `Voy`, `Estatus`) VALUES
(1, 2, 1, 1, 'MSC007W', 'Inicio'),
(2, 1, 4, 5, 'MPD112Z', 'Inicio'),
(3, 1, 3, 3, 'PCD008X', 'Inicio'),
(4, 2, 5, 4, 'MER220V', 'Inicio'),
(5, 1, 2, 2, 'ECV503B', 'Inicio'),
(6, 2, 6, 1, 'WRC059M', 'Inicio');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pagos`
--

CREATE TABLE `pagos` (
  `id` int(11) NOT NULL,
  `factura_id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `estado_pago_id` int(11) NOT NULL,
  `nro_comprobante` int(20) NOT NULL,
  `monto` decimal(10,2) NOT NULL,
  `tipo_pago_id` int(11) NOT NULL,
  `fecha_creacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `fecha_operacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `pagos`
--

INSERT INTO `pagos` (`id`, `factura_id`, `usuario_id`, `estado_pago_id`, `nro_comprobante`, `monto`, `tipo_pago_id`, `fecha_creacion`, `fecha_operacion`) VALUES
(1, 1, 1, 1, 1, '800.00', 2, '2026-02-09 23:34:24', '2026-02-09 23:25:00'),
(2, 2, 3, 1, 2, '750.00', 3, '2026-02-09 23:29:34', '2026-02-09 23:13:41'),
(3, 3, 2, 1, 3, '1200.00', 1, '2026-02-09 23:17:32', '2026-02-09 23:17:32'),
(4, 4, 4, 3, 4, '800.00', 1, '2026-02-09 23:29:24', '2026-02-09 23:17:32'),
(5, 5, 1, 4, 5, '1200.00', 3, '2026-02-09 23:20:28', '2026-02-09 23:17:32'),
(6, 6, 2, 2, 6, '750.00', 2, '2026-02-09 23:17:32', '2026-02-09 23:17:32');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `roles`
--

CREATE TABLE `roles` (
  `id` int(11) NOT NULL,
  `nombre_rol` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Nombre único del rol (ej. Administrador, Usuario Operativo)',
  `comentarios` text COLLATE utf8mb4_unicode_ci COMMENT 'Descripción o comentarios sobre el rol'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `roles`
--

INSERT INTO `roles` (`id`, `nombre_rol`, `comentarios`) VALUES
(1, 'Administrador', 'Acceso completo al sistema.'),
(2, 'Usuario Operativo', 'Acceso limitado a operaciones diarias.');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `servicio`
--

CREATE TABLE `servicio` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Nombre del servicio (ej. Pilotaje de Buques, Remolque Portuario)',
  `descripcion` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Descripción detallada del servicio',
  `costo_estimado` decimal(10,2) DEFAULT NULL COMMENT 'Costo estimado o tarifa base del servicio',
  `activo` tinyint(1) NOT NULL DEFAULT '1' COMMENT 'Indica si el servicio está activo o no',
  `fecha_creacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de creación del registro',
  `ultima_actualizacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `servicio`
--

INSERT INTO `servicio` (`id`, `nombre`, `descripcion`, `costo_estimado`, `activo`, `fecha_creacion`, `ultima_actualizacion`) VALUES
(1, 'Amarre y Desamarre', 'Servicio de amarre a los buques ', '800.00', 1, '2025-05-31 20:57:49', '2026-02-09 22:03:03'),
(2, 'Recolección de desechos e inspección de agua de Lastre ', 'Servicios de recolección de desechos e inspección y cambio de agua de lastre  ', '1200.00', 1, '2025-05-31 20:57:49', '2026-02-09 23:19:27'),
(3, 'Traslado de Autoridades', 'Servicio de transporte y traslado de autoridades de agencia naviera', '750.00', 1, '2026-02-09 22:04:07', '2026-02-09 22:04:07');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `soporte`
--

CREATE TABLE `soporte` (
  `id` int(11) NOT NULL,
  `pagos_id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `soporte` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `condicion` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `fecha` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `soporte`
--

INSERT INTO `soporte` (`id`, `pagos_id`, `usuario_id`, `soporte`, `condicion`, `fecha`) VALUES
(1, 1, 1, 'la operación se realizó de manera exitosa', 'sin novedad', '2026-02-09 23:23:20'),
(2, 3, 2, 'la operacion se realizo de manera exitosa', 'sin novedad\r\n', '2026-02-09 23:28:57'),
(3, 2, 3, 'la operacion se realizo de manera exitosa', 'sin novedad', '2026-02-09 23:30:21'),
(4, 5, 1, 'La operación fue cancelada', 'cancelada', '2026-02-09 23:26:27'),
(5, 4, 4, 'el pago de la operacion ha fallado', 'fallido', '2026-02-09 23:30:53'),
(6, 6, 2, 'aun no se ha realizado el pago', 'pendiente', '2026-02-09 23:28:29');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `terminales`
--

CREATE TABLE `terminales` (
  `id` int(11) NOT NULL,
  `nombre` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Nombre de la terminal portuaria',
  `ubicacion` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Dirección física o descripción de la ubicación',
  `contacto_responsable` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Nombre del responsable de la terminal',
  `telefono_terminal` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Número de teléfono de la terminal',
  `fecha_registro` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de registro de la terminal'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `terminales`
--

INSERT INTO `terminales` (`id`, `nombre`, `ubicacion`, `contacto_responsable`, `telefono_terminal`, `fecha_registro`) VALUES
(1, 'Terminal Marítima de Puerto Cabello', 'Puerto Cabello, Edo. Carabobo', 'Carlos Pérez', '0242-1234567', '2025-05-31 20:54:41'),
(2, 'Terminal de La Guaira', 'La Guaira, Edo. Vargas', 'Ana García', '0212-7654321', '2025-05-31 20:54:41');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `tipos_pagos`
--

CREATE TABLE `tipos_pagos` (
  `id` int(11) NOT NULL,
  `Nombre` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `Descripcion` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `tipos_pagos`
--

INSERT INTO `tipos_pagos` (`id`, `Nombre`, `Descripcion`) VALUES
(1, 'pago móvil', 'modo de pago rapido y sencillo'),
(2, 'transferencia', 'metodo convencional'),
(3, 'paypal', 'pago digital\r\n');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `trabajadores`
--

CREATE TABLE `trabajadores` (
  `id` int(11) NOT NULL,
  `identificacion` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Número de identificación del trabajador (ej. Cédula)',
  `primer_nombre` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `segundo_nombre` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `primer_apellido` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `segundo_apellido` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `fecha_nacimiento` date DEFAULT NULL COMMENT 'Fecha de nacimiento del trabajador',
  `direccion_residencia` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Dirección de residencia del trabajador',
  `Telefono` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'numero del trabajador, registrado en la empresa',
  `cargo` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'ID del cargo actual del trabajador',
  `estatus` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'ID del estatus actual del trabajador (activo, inactivo, etc.)',
  `fecha_ingreso` date DEFAULT NULL COMMENT 'Fecha de ingreso del trabajador a la empresa',
  `ultima_actualizacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `trabajadores`
--

INSERT INTO `trabajadores` (`id`, `identificacion`, `primer_nombre`, `segundo_nombre`, `primer_apellido`, `segundo_apellido`, `fecha_nacimiento`, `direccion_residencia`, `Telefono`, `cargo`, `estatus`, `fecha_ingreso`, `ultima_actualizacion`) VALUES
(1, '12345678', 'Juan', 'Carlos', 'Perez', 'Gonzalez', '1980-03-15', 'Calle Falsa 123, Valencia', '04121234567', 'Conductor', 'Activo', '2010-06-01', '2026-02-09 22:10:20'),
(2, '30531372', 'Luis', 'Jesus', 'Herrera', 'Torres', '2000-01-01', 'Taborda', '04125458880', 'Supervisor', 'Activo', '2025-06-02', '2026-02-09 22:09:45'),
(3, '31072998', 'José', 'Gregorio', 'Hernández ', 'Aponte ', '2004-08-20', 'goaigoaza,  calle principal casa nro 29', '04124617128', 'amarrador', 'activo', '2025-06-02', '2026-02-09 22:09:21'),
(4, '29942327', 'Steisin ', 'Mildelis', 'Lugo', 'Mirena', '2002-12-23', 'Morillo', '04121792548', 'conductor', 'activo', '2025-06-02', '2026-02-09 22:16:58'),
(5, '30864718', 'Patricia ', 'Veronica', 'Quiñones', 'Camacho', '2004-03-12', 'Borburata', '04127684126', 'operador', 'activo', '2025-06-02', '2026-02-09 22:24:07'),
(6, '8600239', 'Gregorio', 'Jose', 'Hernandez', 'Millan', '1967-03-12', 'Goaigoaza', '04244472375', 'conductor', 'activo', '2025-06-02', '2026-02-09 22:36:03');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `transacciones_servicio`
--

CREATE TABLE `transacciones_servicio` (
  `id` int(11) NOT NULL,
  `Op_id` int(11) NOT NULL COMMENT 'id de las operaciones en la tabla Terminal-Operaciones',
  `servicio_id` int(11) NOT NULL COMMENT 'ID del servicio prestado (fk a servicio.id)',
  `vehiculo_id` int(11) NOT NULL COMMENT 'id del vehiculo',
  `fecha_hora_inicio` datetime NOT NULL COMMENT 'Fecha y hora en que se inició el servicio',
  `fecha_hora_fin` datetime DEFAULT NULL COMMENT 'Fecha y hora en que finalizó el servicio',
  `Condicion` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `costo` decimal(10,2) DEFAULT NULL COMMENT 'Costo final del servicio, puede diferir del estimado',
  `comentarios` text COLLATE utf8mb4_unicode_ci COMMENT 'Detalles adicionales de la prestación del servicio'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `transacciones_servicio`
--

INSERT INTO `transacciones_servicio` (`id`, `Op_id`, `servicio_id`, `vehiculo_id`, `fecha_hora_inicio`, `fecha_hora_fin`, `Condicion`, `costo`, `comentarios`) VALUES
(1, 1, 1, 2, '2025-06-02 00:00:00', '2025-06-04 00:00:00', '', '800.00', 'traslado del personal de amarre'),
(2, 6, 3, 4, '2026-01-02 00:00:00', '2026-01-04 00:00:00', '', '750.00', 'traslado'),
(3, 5, 2, 5, '2026-01-27 00:00:00', '2026-01-28 00:00:00', '', '1200.00', 'recolección de desechos'),
(4, 4, 1, 1, '2026-02-07 00:00:00', '2026-02-09 00:00:00', '', '800.00', 'traslado del personal de amarre'),
(5, 3, 2, 3, '2025-09-15 00:00:00', '2025-09-16 00:00:18', '', '1200.00', 'recolección de desechos'),
(6, 2, 3, 4, '2025-10-20 12:00:00', '2025-10-20 18:00:00', '', '750.00', 'traslado de autoridades');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `correo` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Correo electrónico del usuario (para login)',
  `contrasena_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Hash de la contraseña del usuario (NUNCA la contraseña en texto plano)',
  `rol_id` int(11) NOT NULL COMMENT 'ID del rol/permiso del usuario',
  `estatus` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'ID del estatus del usuario (habilitado, inhabilitado)',
  `fecha_creacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de creación de la cuenta de usuario',
  `last_login_at` datetime DEFAULT NULL COMMENT 'Timestamp del último inicio de sesión',
  `ultima_actualizacion` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `correo`, `contrasena_hash`, `rol_id`, `estatus`, `fecha_creacion`, `last_login_at`, `ultima_actualizacion`) VALUES
(1, 'josegregorio@gmail.com', '15s1sd6f6sd165sc1s', 1, 'activo', '2025-06-07 03:33:06', NULL, '2026-02-09 22:44:04'),
(2, 'luisherrera@gmail.com', 'Luis1234', 1, 'activo', '2026-02-09 22:23:49', NULL, '2026-02-09 22:43:08'),
(3, 'steisinlugo@gmail.com', 'steisin1234', 2, 'activo', '2026-02-09 22:23:49', NULL, '2026-02-09 22:23:49'),
(4, 'patriciaveronica@gmail.com', 'patricia1234', 2, 'activo', '2026-02-09 22:28:51', NULL, '2026-02-09 22:28:51');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `vehiculos`
--

CREATE TABLE `vehiculos` (
  `id` int(11) NOT NULL,
  `placa` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT 'Número de placa del vehículo',
  `modelo` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Modelo del vehículo',
  `marca` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Marca del vehículo',
  `color` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Color del vehículo',
  `tipo_vehiculo` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'Tipo de vehículo (ej. Montacargas, Camión, Vehículo de Servicio)',
  `fecha_registro` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha de registro del vehículo'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `vehiculos`
--

INSERT INTO `vehiculos` (`id`, `placa`, `modelo`, `marca`, `color`, `tipo_vehiculo`, `fecha_registro`) VALUES
(1, 'VDJ-130', 'Malibu', 'Chevrolet', 'Blanco', 'Carro', '2025-06-07 03:20:36'),
(2, 'ABC-123', 'Hilux', 'Toyota', 'Blanco', 'Camioneta', '2025-05-31 20:54:49'),
(3, 'XYZ-789', 'Clark C500', 'Clark', 'Amarillo', 'Montacargas', '2025-05-31 20:54:49'),
(4, 'EDF-456', 'Hilux', 'Toyota', 'Negro', 'Camioneta', '2026-02-09 22:30:56'),
(5, 'OPQ-789', 'Clark C500', 'Clark', 'Naranja', 'Montacarga', '2026-02-09 22:33:32');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `vehiculos_asignaciones`
--

CREATE TABLE `vehiculos_asignaciones` (
  `id` int(11) NOT NULL,
  `vehiculo_id` int(11) NOT NULL,
  `trabajador_id` int(11) NOT NULL,
  `fecha_inicio` date NOT NULL,
  `fecha_fin` date DEFAULT NULL,
  `comentarios` text COLLATE utf8mb4_unicode_ci
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `vehiculos_asignaciones`
--

INSERT INTO `vehiculos_asignaciones` (`id`, `vehiculo_id`, `trabajador_id`, `fecha_inicio`, `fecha_fin`, `comentarios`) VALUES
(1, 2, 1, '2025-06-02', '2025-06-03', 'Fue asignado como conductor de este vehiculo en las fechas correspondientes'),
(2, 1, 6, '2025-03-02', '2026-08-16', 'Asignado a este vehículo de traslado'),
(3, 4, 4, '2025-06-02', '2026-06-23', 'Asignada a este vehículo de traslado'),
(4, 3, 1, '2025-03-02', '2026-09-25', 'Asignado como conductor de este montacarga'),
(5, 5, 6, '2025-06-02', '2026-06-23', 'Asignado como conductor de este montacarga');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `buques`
--
ALTER TABLE `buques`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `estado_pago`
--
ALTER TABLE `estado_pago`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `facturas`
--
ALTER TABLE `facturas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_transaccion_servicio_id` (`Transaccion_servicio_id`);

--
-- Indices de la tabla `navieras`
--
ALTER TABLE `navieras`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `rif` (`rif`),
  ADD UNIQUE KEY `idx_nombre_juridico_unique` (`nombre_juridico`(191));

--
-- Indices de la tabla `operaciones`
--
ALTER TABLE `operaciones`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_terminal_id` (`terminal_id`),
  ADD KEY `fk_buque_id` (`buque_id`),
  ADD KEY `fk_agencia_id` (`agencia_id`);

--
-- Indices de la tabla `pagos`
--
ALTER TABLE `pagos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_factura_id` (`factura_id`),
  ADD KEY `id_usuario` (`usuario_id`),
  ADD KEY `fk_estado_pago` (`estado_pago_id`),
  ADD KEY `fk_tipo_pago` (`tipo_pago_id`);

--
-- Indices de la tabla `roles`
--
ALTER TABLE `roles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre_rol` (`nombre_rol`);

--
-- Indices de la tabla `servicio`
--
ALTER TABLE `servicio`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `soporte`
--
ALTER TABLE `soporte`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_pagos_id` (`pagos_id`),
  ADD KEY `fk_usuario` (`usuario_id`);

--
-- Indices de la tabla `terminales`
--
ALTER TABLE `terminales`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`(191));

--
-- Indices de la tabla `tipos_pagos`
--
ALTER TABLE `tipos_pagos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `trabajadores`
--
ALTER TABLE `trabajadores`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `identificacion` (`identificacion`);

--
-- Indices de la tabla `transacciones_servicio`
--
ALTER TABLE `transacciones_servicio`
  ADD PRIMARY KEY (`id`),
  ADD KEY `servicio_id` (`servicio_id`),
  ADD KEY `fk_top_id` (`Op_id`),
  ADD KEY `fk_vehiculo_id` (`vehiculo_id`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `correo` (`correo`),
  ADD KEY `rol_id` (`rol_id`);

--
-- Indices de la tabla `vehiculos`
--
ALTER TABLE `vehiculos`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `placa` (`placa`);

--
-- Indices de la tabla `vehiculos_asignaciones`
--
ALTER TABLE `vehiculos_asignaciones`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `idx_asignacion_unica` (`vehiculo_id`,`trabajador_id`,`fecha_inicio`),
  ADD KEY `trabajador_id` (`trabajador_id`),
  ADD KEY `vehiculo_id` (`vehiculo_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `buques`
--
ALTER TABLE `buques`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `estado_pago`
--
ALTER TABLE `estado_pago`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `facturas`
--
ALTER TABLE `facturas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `navieras`
--
ALTER TABLE `navieras`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT de la tabla `operaciones`
--
ALTER TABLE `operaciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT COMMENT 'identificador de la tabla ', AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `pagos`
--
ALTER TABLE `pagos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `roles`
--
ALTER TABLE `roles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `servicio`
--
ALTER TABLE `servicio`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `soporte`
--
ALTER TABLE `soporte`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `terminales`
--
ALTER TABLE `terminales`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `tipos_pagos`
--
ALTER TABLE `tipos_pagos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `trabajadores`
--
ALTER TABLE `trabajadores`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `transacciones_servicio`
--
ALTER TABLE `transacciones_servicio`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `vehiculos`
--
ALTER TABLE `vehiculos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `vehiculos_asignaciones`
--
ALTER TABLE `vehiculos_asignaciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `facturas`
--
ALTER TABLE `facturas`
  ADD CONSTRAINT `fk_transaccion_servicio_id` FOREIGN KEY (`Transaccion_servicio_id`) REFERENCES `transacciones_servicio` (`id`);

--
-- Filtros para la tabla `operaciones`
--
ALTER TABLE `operaciones`
  ADD CONSTRAINT `fk_agencia_id` FOREIGN KEY (`agencia_id`) REFERENCES `navieras` (`id`),
  ADD CONSTRAINT `fk_buque_id` FOREIGN KEY (`buque_id`) REFERENCES `buques` (`id`),
  ADD CONSTRAINT `fk_terminal_id` FOREIGN KEY (`terminal_id`) REFERENCES `terminales` (`id`);

--
-- Filtros para la tabla `pagos`
--
ALTER TABLE `pagos`
  ADD CONSTRAINT `fk_estado_pago` FOREIGN KEY (`estado_pago_id`) REFERENCES `estado_pago` (`id`),
  ADD CONSTRAINT `fk_factura_id` FOREIGN KEY (`factura_id`) REFERENCES `facturas` (`id`),
  ADD CONSTRAINT `fk_tipo_pago` FOREIGN KEY (`tipo_pago_id`) REFERENCES `tipos_pagos` (`id`),
  ADD CONSTRAINT `id_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `soporte`
--
ALTER TABLE `soporte`
  ADD CONSTRAINT `fk_pagos_id` FOREIGN KEY (`pagos_id`) REFERENCES `pagos` (`id`),
  ADD CONSTRAINT `fk_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `transacciones_servicio`
--
ALTER TABLE `transacciones_servicio`
  ADD CONSTRAINT `fk_top_id` FOREIGN KEY (`Op_id`) REFERENCES `operaciones` (`id`),
  ADD CONSTRAINT `fk_transaccion_servicio` FOREIGN KEY (`servicio_id`) REFERENCES `servicio` (`id`) ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_vehiculo_id` FOREIGN KEY (`vehiculo_id`) REFERENCES `vehiculos` (`id`);

--
-- Filtros para la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD CONSTRAINT `fk_usuarios_rol` FOREIGN KEY (`rol_id`) REFERENCES `roles` (`id`) ON UPDATE CASCADE;

--
-- Filtros para la tabla `vehiculos_asignaciones`
--
ALTER TABLE `vehiculos_asignaciones`
  ADD CONSTRAINT `fk_asignacion_trabajador` FOREIGN KEY (`trabajador_id`) REFERENCES `trabajadores` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_asignacion_vehiculo` FOREIGN KEY (`vehiculo_id`) REFERENCES `vehiculos` (`id`) ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
