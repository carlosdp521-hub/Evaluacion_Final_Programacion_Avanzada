-- Instalación inicial no destructiva de AgenciaVehiculos (MySQL 8.x).
-- No elimina la base de datos ni las tablas existentes.
-- Para un reinicio intencional, revise reset_database.sql y respalde primero.

CREATE DATABASE IF NOT EXISTS AgenciaVehiculos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE AgenciaVehiculos;

CREATE TABLE IF NOT EXISTS Vehiculos (
 id INT AUTO_INCREMENT PRIMARY KEY,
 marca VARCHAR(50) NOT NULL,
 modelo VARCHAR(50) NOT NULL,
 anio INT NOT NULL,
 combustible ENUM('Gasolina','Diésel','Híbrido','Eléctrico') NOT NULL,
 valor_diario DECIMAL(10,2) NOT NULL DEFAULT 0,
 observaciones VARCHAR(255) DEFAULT '',
 imagen VARCHAR(255) DEFAULT '',
 estado ENUM('Disponible','Arrendado') NOT NULL DEFAULT 'Disponible',
 CONSTRAINT chk_anio CHECK (anio BETWEEN 1990 AND 2100),
 CONSTRAINT chk_valor CHECK (valor_diario >= 0)
) ENGINE=InnoDB;

CREATE INDEX idx_vehiculos_marca ON Vehiculos(marca);
CREATE INDEX idx_vehiculos_modelo ON Vehiculos(modelo);

CREATE TABLE IF NOT EXISTS Clientes (
 id INT AUTO_INCREMENT PRIMARY KEY,
 rut VARCHAR(20) NOT NULL UNIQUE,
 nombre VARCHAR(100) NOT NULL,
 telefono VARCHAR(30) NOT NULL,
 email VARCHAR(100) DEFAULT ''
) ENGINE=InnoDB;
CREATE INDEX idx_clientes_nombre ON Clientes(nombre);

CREATE TABLE IF NOT EXISTS Arriendos (
 id INT AUTO_INCREMENT PRIMARY KEY,
 cliente_id INT NOT NULL,
 vehiculo_id INT NOT NULL,
 fecha_inicio DATE NOT NULL,
 fecha_termino DATE NOT NULL,
 valor_diario DECIMAL(10,2) NOT NULL,
 total DECIMAL(12,2) NOT NULL,
 estado ENUM('Activo','Finalizado') NOT NULL DEFAULT 'Activo',
 CONSTRAINT fk_arriendo_cliente FOREIGN KEY(cliente_id) REFERENCES Clientes(id) ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT fk_arriendo_vehiculo FOREIGN KEY(vehiculo_id) REFERENCES Vehiculos(id) ON UPDATE CASCADE ON DELETE RESTRICT,
 CONSTRAINT chk_fechas CHECK(fecha_termino > fecha_inicio)
) ENGINE=InnoDB;
CREATE INDEX idx_arriendos_cliente ON Arriendos(cliente_id);
CREATE INDEX idx_arriendos_vehiculo ON Arriendos(vehiculo_id);

-- Datos de demostración: no duplicar registros existentes.
INSERT INTO Vehiculos (marca,modelo,anio,combustible,valor_diario,observaciones,imagen,estado) SELECT 'Toyota','Corolla',2022,'Gasolina',45000,'','','Arrendado' WHERE NOT EXISTS (SELECT 1 FROM Vehiculos WHERE marca='Toyota' AND modelo='Corolla');
INSERT INTO Vehiculos (marca,modelo,anio,combustible,valor_diario,observaciones,imagen,estado) SELECT 'Honda','Civic',2023,'Gasolina',48000,'','','Disponible' WHERE NOT EXISTS (SELECT 1 FROM Vehiculos WHERE marca='Honda' AND modelo='Civic');
INSERT INTO Vehiculos (marca,modelo,anio,combustible,valor_diario,observaciones,imagen,estado) SELECT 'Ford','Escape',2024,'Híbrido',65000,'','','Disponible' WHERE NOT EXISTS (SELECT 1 FROM Vehiculos WHERE marca='Ford' AND modelo='Escape');
INSERT INTO Clientes (rut,nombre,telefono,email) SELECT '11.111.111-1','Juan Pérez','987654321','juan@correo.cl' WHERE NOT EXISTS (SELECT 1 FROM Clientes WHERE rut='11.111.111-1');
INSERT INTO Clientes (rut,nombre,telefono,email) SELECT '22.222.222-2','María González','912345678','maria@correo.cl' WHERE NOT EXISTS (SELECT 1 FROM Clientes WHERE rut='22.222.222-2');
