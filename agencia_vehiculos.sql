-- =====================================================
-- agencia_vehiculos.sql (Versión corregida)
-- Base de Datos: AgenciaVehiculos
-- Compatible con MySQL 8.x
-- =====================================================

DROP DATABASE IF EXISTS AgenciaVehiculos;
CREATE DATABASE AgenciaVehiculos
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE AgenciaVehiculos;

-- ==========================================
-- TABLA VEHICULOS
-- ==========================================

CREATE TABLE Vehiculos (

    id INT AUTO_INCREMENT PRIMARY KEY,

    marca VARCHAR(50) NOT NULL,

    modelo VARCHAR(50) NOT NULL,

    anio INT NOT NULL,

    combustible ENUM(
        'Gasolina',
        'Diésel',
        'Híbrido',
        'Eléctrico'
    ) NOT NULL,

    valor_diario DECIMAL(10,2) NOT NULL DEFAULT 0,

    observaciones VARCHAR(255) DEFAULT '',

    imagen VARCHAR(255) DEFAULT '',

    estado ENUM(
        'Disponible',
        'Arrendado'
    ) NOT NULL DEFAULT 'Disponible',

    CONSTRAINT chk_anio
        CHECK (anio BETWEEN 1990 AND 2100),

    CONSTRAINT chk_valor
        CHECK (valor_diario >= 0)

);

CREATE INDEX idx_vehiculos_marca
ON Vehiculos(marca);

CREATE INDEX idx_vehiculos_modelo
ON Vehiculos(modelo);

-- ==========================================
-- TABLA CLIENTES
-- ==========================================

CREATE TABLE Clientes (

    id INT AUTO_INCREMENT PRIMARY KEY,

    rut VARCHAR(20) NOT NULL UNIQUE,

    nombre VARCHAR(100) NOT NULL,

    telefono VARCHAR(30) NOT NULL,

    email VARCHAR(100) DEFAULT ''

);

CREATE INDEX idx_clientes_nombre
ON Clientes(nombre);

-- ==========================================
-- TABLA ARRIENDOS
-- ==========================================

CREATE TABLE Arriendos (

    id INT AUTO_INCREMENT PRIMARY KEY,

    cliente_id INT NOT NULL,

    vehiculo_id INT NOT NULL,

    fecha_inicio DATE NOT NULL,

    fecha_termino DATE NOT NULL,

    valor_diario DECIMAL(10,2) NOT NULL,

    total DECIMAL(12,2) NOT NULL,

    estado ENUM(
        'Activo',
        'Finalizado'
    ) NOT NULL DEFAULT 'Activo',

    CONSTRAINT fk_arriendo_cliente
        FOREIGN KEY(cliente_id)
        REFERENCES Clientes(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT fk_arriendo_vehiculo
        FOREIGN KEY(vehiculo_id)
        REFERENCES Vehiculos(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT chk_fechas
        CHECK(fecha_termino > fecha_inicio)

);

CREATE INDEX idx_arriendos_cliente
ON Arriendos(cliente_id);

CREATE INDEX idx_arriendos_vehiculo
ON Arriendos(vehiculo_id);

-- ==========================================
-- DATOS DE EJEMPLO
-- ==========================================

INSERT INTO Vehiculos
(marca,modelo,anio,combustible,valor_diario,observaciones,imagen,estado)
VALUES
('Toyota','Corolla',2022,'Gasolina',45000,'','','Arrendado'),
('Honda','Civic',2023,'Gasolina',48000,'','','Disponible'),
('Ford','Escape',2024,'Híbrido',65000,'','','Disponible');

INSERT INTO Clientes
(rut,nombre,telefono,email)
VALUES
('11.111.111-1','Juan Pérez','987654321','juan@correo.cl'),
('22.222.222-2','María González','912345678','maria@correo.cl');

INSERT INTO Arriendos
(cliente_id,vehiculo_id,fecha_inicio,fecha_termino,valor_diario,total,estado)
VALUES
(1,1,'2026-08-01','2026-08-05',45000,180000,'Activo');
