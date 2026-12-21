# Sistema de Gestión de Vehículos — v3.0

Aplicación de escritorio desarrollada con Tkinter y MySQL para administrar
vehículos, clientes y arriendos de una agencia.

## Módulos

- **Vehículos:** registro, edición, eliminación, búsqueda, imágenes y KPI.
- **Clientes:** registro, edición, eliminación y búsqueda por RUT, nombre o correo.
- **Arriendos:** registro con cliente y vehículo disponible, cálculo automático
  del total y finalización/devolución del vehículo.
- **Informes:** resumen de clientes, arriendos, ingresos y vehículos más arrendados.

Un vehículo con arriendo activo queda en estado **Arrendado**. Al finalizar el
arriendo vuelve automáticamente a estado **Disponible**.

## Requisitos

- Python 3.9 o superior
- MySQL 8.x
- Dependencias de `requirements.txt`

## Instalación

1. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

2. Configura la conexión a MySQL mediante variables de entorno si no usarás
   los valores por defecto:

   ```bash
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=tu_password
   DB_NAME=AgenciaVehiculos
   ```

3. Ejecuta `agencia_vehiculos.sql` en MySQL y luego inicia la aplicación:

   ```bash
   python main.py
   ```

## Importante

El script SQL contiene `DROP DATABASE IF EXISTS AgenciaVehiculos`; por ello
elimina toda la base de datos anterior antes de crear las tablas y los datos de
ejemplo. Úsalo solo cuando quieras reiniciar el entorno.


## Pruebas automatizadas

Ejecuta las pruebas del modelo de vehículo con:

```bash
python -m unittest discover -s tests -v
```

La integración continua ejecuta las pruebas y comprueba la sintaxis de los módulos Python. No requiere una instancia MySQL para las pruebas del modelo.

## Archivos locales

Los bytecode de Python (`__pycache__/` y `*.pyc`), entornos virtuales y archivos de credenciales no deben versionarse. Las imágenes de demostración se conservan mientras no se confirme que ninguna base de datos local depende de sus rutas.
