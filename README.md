# Sistema de Gestión de Vehículos — v3.1

Aplicación de escritorio desarrollada con Python, Tkinter y MySQL para administrar vehículos, clientes y arriendos de una agencia.

## Módulos
- **Vehículos:** registro, edición, eliminación, búsqueda, imágenes e indicadores KPI.
- **Clientes:** registro, edición, eliminación y búsqueda por RUT, nombre o correo.
- **Arriendos:** registro con cliente y vehículo disponible, cálculo del total y finalización/devolución.
- **Informes:** resumen de clientes, arriendos, ingresos y vehículos más arrendados.

Un vehículo con arriendo activo queda en estado **Arrendado**. Al finalizar el arriendo vuelve a estado **Disponible**.

## Requisitos
- Python 3.9 o superior.
- MySQL 8.x.
- Dependencias indicadas en `requirements.txt`.

## Instalación
1. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

2. Crea la estructura inicial ejecutando `agencia_vehiculos.sql` en MySQL.
   Este instalador es no destructivo: no elimina la base de datos ni sus tablas existentes.
3. Configura las variables de entorno si tu instalación requiere valores distintos. `.env.example` es una plantilla de referencia: Python no la carga automáticamente.

   | Variable | Valor local de ejemplo |
   |---|---|
   | `APP_ENV` | `development` |
   | `DB_HOST` | `127.0.0.1` |
   | `DB_PORT` | `3306` |
   | `DB_USER` | `root` |
   | `DB_PASSWORD` | contraseña local de MySQL |
   | `DB_NAME` | `AgenciaVehiculos` |

   En producción define explícitamente `DB_USER` y `DB_PASSWORD`. No guardes credenciales reales en el repositorio.
4. Inicia la aplicación:

   ```bash
   python main.py
   ```

## Seguridad y mantenimiento
- Los errores técnicos de MySQL se registran en el log de Python; la interfaz muestra mensajes generales sin revelar detalles de conexión.
- La validación de vehículos rechaza tipos incorrectos, campos de texto inválidos, años fuera de rango y valores diarios negativos, NaN o infinitos.
- `__pycache__/` y archivos locales están excluidos mediante `.gitignore`.

## Pruebas de validación\n\nEjecuta las pruebas unitarias de validación con:\n\n\`\`\`bash\npython -m unittest discover -s tests -v\n\`\`\`\n\n## Reinicio completo de la base de datos
**ADVERTENCIA:** `reset_database.sql` contiene una operación destructiva que elimina permanentemente la base `AgenciaVehiculos` y todos sus datos. Haz un respaldo verificado y detén la aplicación antes de ejecutarlo. Para la instalación normal, usa siempre `agencia_vehiculos.sql`.
