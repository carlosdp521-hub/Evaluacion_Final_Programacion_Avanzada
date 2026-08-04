"""
main.py
---------------------------------
Sistema de Gestión de Vehículos - versión 3.0
Proyecto Final - Programación Avanzada

Novedades de la v3 respecto a la v2:
    - Módulos funcionales de Vehículos, Arriendos, Clientes e Informes
    - Indicadores (KPI) de vehículos, disponibles, arrendados e ingreso diario
    - Valor diario de arriendo y observaciones por vehículo
    - Carga de imagen del vehículo, con vista previa
    - Ventana responsiva (se adapta a monitor / notebook / pantallas chicas)
"""

import os
import sys
import shutil
import uuid
import tkinter as tk
from datetime import date
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog

try:
    from PIL import Image, ImageTk
except ImportError:
    # Pillow es necesario para mostrar y redimensionar las imágenes
    # de los vehículos. Si no está instalado, avisamos con un mensaje
    # claro en vez de fallar con un traceback críptico.
    import tkinter.messagebox as _mb
    _raiz_error = tk.Tk()
    _raiz_error.withdraw()
    _mb.showerror(
        "Falta una dependencia",
        "Este proyecto necesita la librería Pillow para mostrar "
        "imágenes de los vehículos.\n\n"
        "Instálala con:\n\n    pip install Pillow\n\n"
        "y vuelve a ejecutar main.py."
    )
    sys.exit(1)

from crud import (
    agregar_vehiculo,
    mostrar_vehiculos,
    actualizar_vehiculo,
    eliminar_vehiculo,
    buscar_vehiculos,
    obtener_estadisticas,
    listar_clientes,
    guardar_cliente,
    eliminar_cliente,
    opciones_clientes,
    opciones_vehiculos_disponibles,
    listar_arriendos,
    crear_arriendo,
    finalizar_arriendo,
    obtener_informe,
)

# ==============================
# CONSTANTES DE ESTILO
# ==============================

COLOR_FONDO = "#EAF2F8"
COLOR_SIDEBAR = "#1B2631"
COLOR_SIDEBAR_BOTON = "#2E4053"
COLOR_SIDEBAR_ACTIVO = "#2874A6"
COLOR_TITULO_BG = "#154360"
COLOR_TEXTO_CLARO = "#FDFEFE"
COLOR_VERDE = "#2ECC71"
COLOR_AZUL = "#3498DB"
COLOR_ROJO = "#E74C3C"
COLOR_GRIS = "#5D6D7E"
COLOR_NARANJA = "#F39C12"

# Carpeta donde se guardan copias de las imágenes de los vehículos,
# junto al propio proyecto (portable, no depende de rutas absolutas
# del computador donde se haya seleccionado la imagen original).
CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
CARPETA_IMAGENES = os.path.join(CARPETA_BASE, "imagenes_vehiculos")
os.makedirs(CARPETA_IMAGENES, exist_ok=True)

TAMANO_PREVIA = (420, 280)


def ruta_completa_imagen(nombre_archivo):
    """Devuelve la ruta absoluta de una imagen guardada, o None."""

    if not nombre_archivo:
        return None

    ruta = os.path.join(CARPETA_IMAGENES, nombre_archivo)

    return ruta if os.path.isfile(ruta) else None


# ==============================
# VENTANA PRINCIPAL
# ==============================

def main():
    """Construye y ejecuta la ventana principal de la aplicación."""

    ventana = tk.Tk()

    ventana.title("Sistema de Gestión de Vehículos - v3.0")

    ventana.configure(bg=COLOR_FONDO)

    ventana.resizable(True, True)

    # --------------------------------------------------------
    # Tamaño responsivo: se calcula como porcentaje de la
    # pantalla detectada, con límites razonables para verse
    # bien tanto en un monitor grande como en un notebook chico.
    # --------------------------------------------------------
    ventana.update_idletasks()
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()

    ancho_ventana = max(1000, min(int(ancho_pantalla * 0.88), 1300))
    alto_ventana = max(600, min(int(alto_pantalla * 0.88), 850))

    x = (ancho_pantalla // 2) - (ancho_ventana // 2)
    y = max((alto_pantalla // 2) - (alto_ventana // 2), 0)

    ventana.geometry(f"{ancho_ventana}x{alto_ventana}+{x}+{y}")
    ventana.minsize(1000, 560)

    ventana.grid_rowconfigure(1, weight=1)
    ventana.grid_columnconfigure(1, weight=1)

    # Variables de estado (compartidas entre las funciones internas)
    id_seleccionado = None
    imagen_seleccionada = ""     # nombre de archivo pendiente de guardar
    imagen_previa_actual = None  # referencia viva del PhotoImage mostrado
    datos_extra = {}             # id -> (imagen, observaciones), fuera de la tabla

    # ==============================
    # BARRA DE TÍTULO
    # ==============================

    frameTitulo = tk.Frame(ventana, bg=COLOR_TITULO_BG)
    frameTitulo.grid(row=0, column=0, columnspan=2, sticky="ew")

    tk.Label(
        frameTitulo,
        text="Sistema de Gestión de Vehículos",
        font=("Arial", 20, "bold"),
        bg=COLOR_TITULO_BG,
        fg=COLOR_TEXTO_CLARO,
    ).pack(pady=14)

    # ==============================
    # MENÚ LATERAL
    # ==============================

    frameSidebar = tk.Frame(ventana, bg=COLOR_SIDEBAR, width=190)
    frameSidebar.grid(row=1, column=0, sticky="ns")
    frameSidebar.grid_propagate(False)

    tk.Label(
        frameSidebar,
        text="MENÚ",
        font=("Arial", 13, "bold"),
        bg=COLOR_SIDEBAR,
        fg=COLOR_TEXTO_CLARO,
    ).pack(pady=(20, 15))

    btnMenuVehiculos = tk.Button(
        frameSidebar,
        text="🚗  Vehículos",
        font=("Arial", 10, "bold"),
        bg=COLOR_SIDEBAR_ACTIVO,
        fg=COLOR_TEXTO_CLARO,
        anchor="w",
        relief="flat",
        activebackground=COLOR_SIDEBAR_ACTIVO,
        activeforeground=COLOR_TEXTO_CLARO,
        padx=15,
        pady=10,
    )
    btnMenuVehiculos.pack(fill="x", padx=10, pady=4)

    btnMenuArriendos = tk.Button(
        frameSidebar,
        text="📋  Arriendos",
        font=("Arial", 10),
        bg=COLOR_SIDEBAR_BOTON,
        fg=COLOR_TEXTO_CLARO,
        anchor="w",
        relief="flat",
        activebackground=COLOR_SIDEBAR_ACTIVO,
        activeforeground=COLOR_TEXTO_CLARO,
        padx=15,
        pady=10,
    )
    btnMenuArriendos.pack(fill="x", padx=10, pady=4)

    btnMenuClientes = tk.Button(
        frameSidebar,
        text="👥  Clientes",
        font=("Arial", 10),
        bg=COLOR_SIDEBAR_BOTON,
        fg=COLOR_TEXTO_CLARO,
        anchor="w",
        relief="flat",
        activebackground=COLOR_SIDEBAR_ACTIVO,
        activeforeground=COLOR_TEXTO_CLARO,
        padx=15,
        pady=10,
    )
    btnMenuClientes.pack(fill="x", padx=10, pady=4)

    btnMenuInformes = tk.Button(
        frameSidebar,
        text="📊  Informes",
        font=("Arial", 10),
        bg=COLOR_SIDEBAR_BOTON,
        fg=COLOR_TEXTO_CLARO,
        anchor="w",
        relief="flat",
        activebackground=COLOR_SIDEBAR_ACTIVO,
        activeforeground=COLOR_TEXTO_CLARO,
        padx=15,
        pady=10,
    )
    btnMenuInformes.pack(fill="x", padx=10, pady=4)

    def salir():
        if messagebox.askyesno("Confirmar", "¿Desea salir del sistema?"):
            ventana.destroy()

    tk.Button(
        frameSidebar,
        text="🚪  Salir",
        font=("Arial", 10, "bold"),
        bg=COLOR_ROJO,
        fg=COLOR_TEXTO_CLARO,
        relief="flat",
        padx=15,
        pady=10,
        command=salir,
    ).pack(side="bottom", fill="x", padx=10, pady=15)

    # ==============================
    # CONTENIDO (con scroll para pantallas chicas)
    # ==============================

    frameContenedorScroll = tk.Frame(ventana, bg=COLOR_FONDO)
    frameContenedorScroll.grid(row=1, column=1, sticky="nsew")
    frameContenedorScroll.grid_rowconfigure(0, weight=1)
    frameContenedorScroll.grid_columnconfigure(0, weight=1)

    canvasContenido = tk.Canvas(
        frameContenedorScroll, bg=COLOR_FONDO, highlightthickness=0
    )
    scrollContenido = ttk.Scrollbar(
        frameContenedorScroll, orient="vertical", command=canvasContenido.yview
    )

    contenido = tk.Frame(canvasContenido, bg=COLOR_FONDO)

    ventana_contenido = canvasContenido.create_window(
        (0, 0), window=contenido, anchor="n"
    )

    canvasContenido.configure(yscrollcommand=scrollContenido.set)
    canvasContenido.grid(row=0, column=0, sticky="nsew")
    scrollContenido.grid(row=0, column=1, sticky="ns")

    def _actualizar_scrollregion(event=None):
        canvasContenido.configure(scrollregion=canvasContenido.bbox("all"))

    def _centrar_contenido(event):
        canvasContenido.coords(ventana_contenido, event.width / 2, 0)

    contenido.bind("<Configure>", _actualizar_scrollregion)
    canvasContenido.bind("<Configure>", _centrar_contenido)

    def _scroll_mouse(event):
        if event.num == 4:
            canvasContenido.yview_scroll(-1, "units")
        elif event.num == 5:
            canvasContenido.yview_scroll(1, "units")
        else:
            canvasContenido.yview_scroll(int(-1 * (event.delta / 120)), "units")

    canvasContenido.bind_all("<MouseWheel>", _scroll_mouse)
    canvasContenido.bind_all("<Button-4>", _scroll_mouse)
    canvasContenido.bind_all("<Button-5>", _scroll_mouse)

    vistaVehiculos = tk.Frame(contenido, bg=COLOR_FONDO)
    vistaVehiculos.pack(fill="both", expand=True)

    tk.Label(
        vistaVehiculos,
        text="Gestión de Vehículos",
        font=("Arial", 16, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TITULO_BG,
    ).pack(pady=(15, 5))

    # ==============================
    # BARRA DE INDICADORES (KPI)
    # ==============================

    frameKPI = tk.Frame(vistaVehiculos, bg="#FFFFFF", relief="groove", bd=1)
    frameKPI.pack(pady=10, padx=20, fill="x")

    lblKpiTotal = tk.Label(
        frameKPI, text="🚗 Vehículos: 0", font=("Arial", 10, "bold"),
        bg="#FFFFFF", fg="#154360",
    )
    lblKpiTotal.pack(side="left", padx=25, pady=10)

    lblKpiDisponibles = tk.Label(
        frameKPI, text="✅ Disponibles: 0", font=("Arial", 10, "bold"),
        bg="#FFFFFF", fg="#1E8449",
    )
    lblKpiDisponibles.pack(side="left", padx=25, pady=10)

    lblKpiArrendados = tk.Label(
        frameKPI, text="📄 Arrendados: 0", font=("Arial", 10, "bold"),
        bg="#FFFFFF", fg="#B9770E",
    )
    lblKpiArrendados.pack(side="left", padx=25, pady=10)

    lblKpiIngreso = tk.Label(
        frameKPI, text="💰 Ingreso diario: $0", font=("Arial", 10, "bold"),
        bg="#FFFFFF", fg="#7D3C98",
    )
    lblKpiIngreso.pack(side="left", padx=25, pady=10)

    # ==============================
    # FORMULARIO
    # ==============================

    frameFormulario = tk.Frame(vistaVehiculos, bg=COLOR_FONDO)
    frameFormulario.pack(pady=10)

    def _campo(fila, columna, texto):
        tk.Label(
            frameFormulario, text=texto, bg=COLOR_FONDO, font=("Arial", 10)
        ).grid(row=fila, column=columna, padx=(10, 5), pady=8, sticky="e")

    _campo(0, 0, "Marca")
    marca = tk.Entry(frameFormulario, width=28)
    marca.grid(row=0, column=1, padx=(0, 25))

    _campo(0, 2, "Modelo")
    modelo = tk.Entry(frameFormulario, width=28)
    modelo.grid(row=0, column=3)

    _campo(1, 0, "Año")
    anio = tk.Entry(frameFormulario, width=28)
    anio.grid(row=1, column=1, padx=(0, 25))

    _campo(1, 2, "Combustible")
    combustible = ttk.Combobox(
        frameFormulario,
        values=["Gasolina", "Diésel", "Híbrido", "Eléctrico"],
        state="readonly",
        width=26,
    )
    combustible.grid(row=1, column=3)

    _campo(2, 0, "Valor diario ($)")
    valorDiario = tk.Entry(frameFormulario, width=28)
    valorDiario.grid(row=2, column=1, padx=(0, 25))

    _campo(2, 2, "Observaciones")
    observaciones = tk.Entry(frameFormulario, width=28)
    observaciones.grid(row=2, column=3)

    _campo(3, 0, "Estado")
    estado = ttk.Combobox(
        frameFormulario,
        values=["Disponible", "Arrendado"],
        state="readonly",
        width=26,
    )
    estado.current(0)
    estado.grid(row=3, column=1, padx=(0, 25))

    # -- Selección de imagen --
    frameImagen = tk.Frame(vistaVehiculos, bg=COLOR_FONDO)
    frameImagen.pack(pady=(0, 10))

    tk.Label(
        frameImagen, text="Imagen:", bg=COLOR_FONDO, font=("Arial", 10)
    ).pack(side="left", padx=(0, 10))

    lblArchivoImagen = tk.Label(
        frameImagen,
        text="Ninguna imagen seleccionada",
        bg=COLOR_FONDO,
        fg="#5D6D7E",
        font=("Arial", 9, "italic"),
    )

    def mostrar_vista_previa(nombre_archivo):
        """Carga y muestra en el panel derecho la imagen indicada."""

        nonlocal imagen_previa_actual

        canvasVistaPrevia.delete("all")
        ruta = ruta_completa_imagen(nombre_archivo)

        if ruta is None:
            canvasVistaPrevia.create_text(
                TAMANO_PREVIA[0] // 2,
                TAMANO_PREVIA[1] // 2,
                text="Sin imagen",
                fill="#909497",
                font=("Arial", 10),
                anchor="center",
            )
            imagen_previa_actual = None
            return

        try:
            with Image.open(ruta) as img:
                img = img.copy()
                img.thumbnail((TAMANO_PREVIA[0] - 20, TAMANO_PREVIA[1] - 20), Image.LANCZOS)
                foto = ImageTk.PhotoImage(img)
        except Exception:
            canvasVistaPrevia.create_text(
                TAMANO_PREVIA[0] // 2,
                TAMANO_PREVIA[1] // 2,
                text="No se pudo\ncargar la imagen",
                fill="#909497",
                font=("Arial", 10),
                anchor="center",
            )
            imagen_previa_actual = None
            return

        canvasVistaPrevia.create_image(
            TAMANO_PREVIA[0] // 2,
            TAMANO_PREVIA[1] // 2,
            image=foto,
            anchor="center",
        )
        imagen_previa_actual = foto

    def seleccionar_imagen():
        nonlocal imagen_seleccionada

        origen = filedialog.askopenfilename(
            title="Seleccionar imagen del vehículo",
            filetypes=[
                ("Imágenes", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("Todos los archivos", "*.*"),
            ],
        )

        if not origen:
            return

        extension = os.path.splitext(origen)[1].lower()
        nuevo_nombre = f"{uuid.uuid4().hex}{extension}"

        try:
            shutil.copy(origen, os.path.join(CARPETA_IMAGENES, nuevo_nombre))
        except Exception as error:
            messagebox.showerror(
                "Error", f"No se pudo copiar la imagen.\n\n{error}"
            )
            return

        imagen_seleccionada = nuevo_nombre
        lblArchivoImagen.config(
            text=os.path.basename(origen), fg="#154360"
        )
        mostrar_vista_previa(nuevo_nombre)

    tk.Button(
        frameImagen,
        text="Seleccionar imagen",
        bg=COLOR_AZUL,
        fg="white",
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=10,
        pady=4,
        command=seleccionar_imagen,
    ).pack(side="left")

    def quitar_imagen():
        nonlocal imagen_seleccionada
        imagen_seleccionada = ""
        lblArchivoImagen.config(text="Ninguna imagen seleccionada", fg="#5D6D7E")
        mostrar_vista_previa("")

    tk.Button(
        frameImagen,
        text="Quitar imagen",
        bg=COLOR_GRIS,
        fg="white",
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=10,
        pady=4,
        command=quitar_imagen,
    ).pack(side="left", padx=(8, 0))

    lblArchivoImagen.pack(side="left", padx=15)

    # ==============================
    # BOTONES DE ACCIÓN
    # ==============================

    frameBotones = tk.Frame(vistaVehiculos, bg=COLOR_FONDO)
    frameBotones.pack(pady=15)

    def _boton_accion(padre, texto, color, comando):
        return tk.Button(
            padre,
            text=texto,
            width=14,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            command=comando,
        )

    # ==============================
    # BÚSQUEDA
    # ==============================

    frameBusqueda = tk.Frame(vistaVehiculos, bg=COLOR_FONDO)
    frameBusqueda.pack(pady=(0, 10))

    tk.Label(
        frameBusqueda, text="Buscar:", bg=COLOR_FONDO, font=("Arial", 10, "bold")
    ).pack(side="left")

    txtBuscar = tk.Entry(frameBusqueda, width=40)
    txtBuscar.pack(side="left", padx=5)

    # ==============================
    # TABLA + VISTA PREVIA
    # ==============================

    frameInferior = tk.Frame(vistaVehiculos, bg=COLOR_FONDO)
    frameInferior.pack(pady=10, padx=20, fill="both", expand=True)

    frameTablaWrap = tk.Frame(frameInferior, bg=COLOR_FONDO)
    frameTablaWrap.pack(side="left", fill="both", expand=True)

    tk.Label(
        frameTablaWrap,
        text="Vehículos Registrados",
        font=("Arial", 12, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_TITULO_BG,
    ).pack(pady=(0, 8))

    frameTabla = tk.Frame(frameTablaWrap, bg=COLOR_FONDO)
    frameTabla.pack(fill="both", expand=True)

    scroll = ttk.Scrollbar(frameTabla)
    scroll.pack(side="right", fill="y")

    tabla = ttk.Treeview(frameTabla, yscrollcommand=scroll.set, height=10)
    scroll.config(command=tabla.yview)

    tabla["columns"] = ("Marca", "Modelo", "Año", "Combustible", "Valor", "Estado")

    tabla.column("#0", width=50, anchor="center")
    tabla.column("Marca", width=110)
    tabla.column("Modelo", width=110)
    tabla.column("Año", width=60, anchor="center")
    tabla.column("Combustible", width=100)
    tabla.column("Valor", width=90, anchor="e")
    tabla.column("Estado", width=100, anchor="center")

    tabla.heading("#0", text="ID")
    tabla.heading("Marca", text="Marca")
    tabla.heading("Modelo", text="Modelo")
    tabla.heading("Año", text="Año")
    tabla.heading("Combustible", text="Combustible")
    tabla.heading("Valor", text="Valor")
    tabla.heading("Estado", text="Estado")

    tabla.pack(fill="both", expand=True)

    # -- Panel "Vista Previa" --
    frameVistaPrevia = tk.Frame(frameInferior, bg="#FFFFFF", relief="groove", bd=1)
    frameVistaPrevia.pack(side="left", padx=(20, 0), fill="both", expand=False, ipadx=5, ipady=5)

    tk.Label(
        frameVistaPrevia,
        text="Vista Previa",
        font=("Arial", 12, "bold"),
        bg="#FFFFFF",
        fg=COLOR_TITULO_BG,
    ).pack(pady=(10, 5), padx=15)

    canvasVistaPrevia = tk.Canvas(
        frameVistaPrevia,
        width=TAMANO_PREVIA[0],
        height=TAMANO_PREVIA[1],
        bg="#F4F6F6",
        highlightthickness=1,
        highlightbackground="#D5D8DC",
    )
    canvasVistaPrevia.pack(padx=15, pady=(0, 15))

    # =====================================
    # LIMPIAR FORMULARIO
    # =====================================

    def limpiar():
        nonlocal id_seleccionado, imagen_seleccionada

        id_seleccionado = None
        imagen_seleccionada = ""

        tabla.selection_remove(tabla.selection())

        marca.delete(0, tk.END)
        modelo.delete(0, tk.END)
        anio.delete(0, tk.END)
        combustible.set("")
        valorDiario.delete(0, tk.END)
        observaciones.delete(0, tk.END)
        estado.current(0)

        lblArchivoImagen.config(text="Ninguna imagen seleccionada", fg="#5D6D7E")
        mostrar_vista_previa("")

        txtBuscar.delete(0, tk.END)
        cargar_tabla()

        marca.focus()

    # =====================================
    # ESTADÍSTICAS (KPI)
    # =====================================

    def refrescar_estadisticas():
        total, disponibles, arrendados, ingreso = obtener_estadisticas()

        lblKpiTotal.config(text=f"🚗 Vehículos: {total}")
        lblKpiDisponibles.config(text=f"✅ Disponibles: {disponibles}")
        lblKpiArrendados.config(text=f"📄 Arrendados: {arrendados}")
        lblKpiIngreso.config(text=f"💰 Ingreso diario: ${ingreso:,.0f}")

    # =====================================
    # CARGAR TABLA
    # =====================================

    def _llenar_tabla(registros):
        for fila in tabla.get_children():
            tabla.delete(fila)

        datos_extra.clear()

        for registro in registros:
            (
                id_reg, marca_reg, modelo_reg, anio_reg, combustible_reg,
                valor_reg, observaciones_reg, imagen_reg, estado_reg,
            ) = registro

            tabla.insert(
                "",
                "end",
                text=id_reg,
                values=(
                    marca_reg,
                    modelo_reg,
                    anio_reg,
                    combustible_reg,
                    f"${float(valor_reg):,.0f}",
                    estado_reg,
                ),
            )

            # Observaciones e imagen no se muestran como columnas de la
            # tabla; se guardan aparte y se recuperan al seleccionar la fila.
            datos_extra[int(id_reg)] = (imagen_reg or "", observaciones_reg or "")

        refrescar_estadisticas()

    def _imagen_en_uso(nombre_imagen, excluir_id=None):
        if not nombre_imagen:
            return False

        for registro in mostrar_vehiculos():
            id_reg = registro[0]
            imagen_reg = registro[7] or ""
            if imagen_reg == nombre_imagen and id_reg != excluir_id:
                return True

        return False

    def cargar_tabla():
        _llenar_tabla(mostrar_vehiculos())

    # =====================================
    # AGREGAR
    # =====================================

    def agregar():
        marca_txt = marca.get().strip()
        modelo_txt = modelo.get().strip()
        combustible_txt = combustible.get().strip()
        estado_txt = estado.get().strip()
        observaciones_txt = observaciones.get().strip()

        if (
            marca_txt == "" or modelo_txt == "" or anio.get().strip() == "" or
            combustible_txt == "" or valorDiario.get().strip() == "" or
            estado_txt == ""
        ):
            messagebox.showwarning("Advertencia", "Complete todos los campos obligatorios.")
            return

        try:
            anio_int = int(anio.get().strip())
        except ValueError:
            messagebox.showerror("Error", "El año debe ser numérico.")
            return

        try:
            valor_float = float(valorDiario.get().strip())
        except ValueError:
            messagebox.showerror("Error", "El valor diario debe ser numérico.")
            return

        if agregar_vehiculo(
            marca_txt, modelo_txt, anio_int, combustible_txt,
            valor_float, observaciones_txt, imagen_seleccionada, estado_txt
        ):
            limpiar()
            cargar_tabla()

    # =====================================
    # ACTUALIZAR
    # =====================================

    def actualizar():
        if id_seleccionado is None:
            messagebox.showwarning("Advertencia", "Seleccione un vehículo.")
            return

        imagen_original = datos_extra.get(id_seleccionado, ("", ""))[0]

        marca_txt = marca.get().strip()
        modelo_txt = modelo.get().strip()
        combustible_txt = combustible.get().strip()
        estado_txt = estado.get().strip()
        observaciones_txt = observaciones.get().strip()

        if (
            marca_txt == "" or modelo_txt == "" or anio.get().strip() == "" or
            combustible_txt == "" or valorDiario.get().strip() == "" or
            estado_txt == ""
        ):
            messagebox.showwarning("Advertencia", "Complete todos los campos obligatorios.")
            return

        try:
            anio_int = int(anio.get().strip())
        except ValueError:
            messagebox.showerror("Error", "El año debe ser numérico.")
            return

        try:
            valor_float = float(valorDiario.get().strip())
        except ValueError:
            messagebox.showerror("Error", "El valor diario debe ser numérico.")
            return

        if actualizar_vehiculo(
            id_seleccionado, marca_txt, modelo_txt, anio_int, combustible_txt,
            valor_float, observaciones_txt, imagen_seleccionada, estado_txt
        ):
            if imagen_original and imagen_original != imagen_seleccionada:
                if not _imagen_en_uso(imagen_original, excluir_id=id_seleccionado):
                    ruta = ruta_completa_imagen(imagen_original)
                    if ruta:
                        try:
                            os.remove(ruta)
                        except OSError:
                            pass

            limpiar()
            cargar_tabla()

    # =====================================
    # ELIMINAR
    # =====================================

    def eliminar():
        if id_seleccionado is None:
            messagebox.showwarning("Advertencia", "Seleccione un vehículo.")
            return

        if messagebox.askyesno("Confirmar", "¿Desea eliminar este vehículo?"):

            imagen_reg, _ = datos_extra.get(id_seleccionado, ("", ""))

            if eliminar_vehiculo(id_seleccionado):
                # Si el vehículo tenía una imagen propia y ningún otro
                # registro la está usando, se borra también del disco
                # para no dejar archivos huérfanos en imagenes_vehiculos/.
                if imagen_reg and not _imagen_en_uso(imagen_reg, excluir_id=id_seleccionado):
                    ruta = ruta_completa_imagen(imagen_reg)
                    if ruta:
                        try:
                            os.remove(ruta)
                        except OSError:
                            pass

            limpiar()
            cargar_tabla()

    # =====================================
    # BUSCAR
    # =====================================

    def buscar(event=None):
        texto = txtBuscar.get().strip()

        if texto == "":
            registros = mostrar_vehiculos()
        else:
            registros = buscar_vehiculos(texto)

        _llenar_tabla(registros)

    # =====================================
    # SELECCIONAR REGISTRO DE LA TABLA
    # =====================================

    def seleccionar(event):
        nonlocal id_seleccionado, imagen_seleccionada

        elemento = tabla.focus()

        if elemento == "":
            return

        datos = tabla.item(elemento)

        id_seleccionado = int(datos["text"])
        valores = datos["values"]
        imagen_reg, observaciones_reg = datos_extra.get(id_seleccionado, ("", ""))

        marca.delete(0, tk.END)
        marca.insert(0, valores[0])

        modelo.delete(0, tk.END)
        modelo.insert(0, valores[1])

        anio.delete(0, tk.END)
        anio.insert(0, valores[2])

        combustible.set(valores[3])

        valorDiario.delete(0, tk.END)
        valor_num = str(valores[4]).replace("$", "").replace(",", "")
        valorDiario.insert(0, valor_num)

        estado.set(valores[5])

        observaciones.delete(0, tk.END)
        observaciones.insert(0, observaciones_reg)

        imagen_seleccionada = imagen_reg

        if imagen_reg:
            lblArchivoImagen.config(text=imagen_reg, fg="#154360")
        else:
            lblArchivoImagen.config(text="Ninguna imagen seleccionada", fg="#5D6D7E")

        mostrar_vista_previa(imagen_reg)

    # =====================================
    # CONFIGURAR BOTONES DE ACCIÓN
    # =====================================

    _boton_accion(frameBotones, "Registrar", COLOR_VERDE, agregar).grid(row=0, column=0, padx=5)
    _boton_accion(frameBotones, "Actualizar", COLOR_AZUL, actualizar).grid(row=0, column=1, padx=5)
    _boton_accion(frameBotones, "Eliminar", COLOR_ROJO, eliminar).grid(row=0, column=2, padx=5)
    _boton_accion(frameBotones, "Limpiar", COLOR_GRIS, limpiar).grid(row=0, column=3, padx=5)

    # =====================================
    # EVENTOS
    # =====================================

    tabla.bind("<<TreeviewSelect>>", seleccionar)
    txtBuscar.bind("<KeyRelease>", buscar)

    # =====================================
    # MÓDULOS V3: CLIENTES, ARRIENDOS E INFORMES
    # =====================================

    vistaActual = vistaVehiculos

    def activar_vista(vista, boton):
        nonlocal vistaActual
        vistaActual.pack_forget()
        vista.pack(fill="both", expand=True)
        vistaActual = vista
        for item in (btnMenuVehiculos, btnMenuArriendos, btnMenuClientes, btnMenuInformes):
            item.config(bg=COLOR_SIDEBAR_BOTON, font=("Arial", 10))
        boton.config(bg=COLOR_SIDEBAR_ACTIVO, font=("Arial", 10, "bold"))
        canvasContenido.yview_moveto(0)

    # -- Clientes --
    vistaClientes = tk.Frame(contenido, bg=COLOR_FONDO)
    tk.Label(vistaClientes, text="Gestión de Clientes", font=("Arial", 16, "bold"),
             bg=COLOR_FONDO, fg=COLOR_TITULO_BG).pack(pady=(15, 12))
    formCliente = tk.Frame(vistaClientes, bg=COLOR_FONDO)
    formCliente.pack(pady=5)
    for fila, texto in enumerate(("RUT", "Nombre", "Teléfono", "Correo electrónico")):
        tk.Label(formCliente, text=texto, bg=COLOR_FONDO, font=("Arial", 10)).grid(
            row=fila, column=0, padx=8, pady=5, sticky="e")
    rutCliente = tk.Entry(formCliente, width=38)
    nombreCliente = tk.Entry(formCliente, width=38)
    telefonoCliente = tk.Entry(formCliente, width=38)
    emailCliente = tk.Entry(formCliente, width=38)
    for fila, campo in enumerate((rutCliente, nombreCliente, telefonoCliente, emailCliente)):
        campo.grid(row=fila, column=1, padx=8, pady=5)
    idClienteSeleccionado = None

    barraCliente = tk.Frame(vistaClientes, bg=COLOR_FONDO)
    barraCliente.pack(pady=8)
    tk.Label(barraCliente, text="Buscar:", bg=COLOR_FONDO).pack(side="left")
    buscarCliente = tk.Entry(barraCliente, width=42)
    buscarCliente.pack(side="left", padx=6)
    tablaClientes = ttk.Treeview(vistaClientes, columns=("RUT", "Nombre", "Teléfono", "Correo"), height=11)
    tablaClientes.heading("#0", text="ID")
    tablaClientes.column("#0", width=55, anchor="center")
    for columna, ancho in (("RUT", 130), ("Nombre", 210), ("Teléfono", 130), ("Correo", 220)):
        tablaClientes.heading(columna, text=columna)
        tablaClientes.column(columna, width=ancho)
    tablaClientes.pack(padx=25, pady=5, fill="x")

    def cargar_clientes(event=None):
        tablaClientes.delete(*tablaClientes.get_children())
        for registro in listar_clientes(buscarCliente.get().strip()):
            tablaClientes.insert("", "end", text=registro[0], values=registro[1:])

    def limpiar_cliente():
        nonlocal idClienteSeleccionado
        idClienteSeleccionado = None
        for campo in (rutCliente, nombreCliente, telefonoCliente, emailCliente):
            campo.delete(0, tk.END)
        tablaClientes.selection_remove(tablaClientes.selection())

    def guardar_cliente_ui():
        if guardar_cliente(rutCliente.get(), nombreCliente.get(), telefonoCliente.get(), emailCliente.get(), idClienteSeleccionado):
            limpiar_cliente()
            cargar_clientes()

    def seleccionar_cliente(event=None):
        nonlocal idClienteSeleccionado
        item = tablaClientes.focus()
        if not item:
            return
        datos = tablaClientes.item(item)
        idClienteSeleccionado = int(datos["text"])
        for campo, valor in zip((rutCliente, nombreCliente, telefonoCliente, emailCliente), datos["values"]):
            campo.delete(0, tk.END)
            campo.insert(0, valor)

    def eliminar_cliente_ui():
        if idClienteSeleccionado is None:
            messagebox.showwarning("Atención", "Seleccione un cliente.")
        elif messagebox.askyesno("Confirmar", "¿Desea eliminar este cliente?") and eliminar_cliente(idClienteSeleccionado):
            limpiar_cliente()
            cargar_clientes()

    accionesCliente = tk.Frame(vistaClientes, bg=COLOR_FONDO)
    accionesCliente.pack(pady=8)
    _boton_accion(accionesCliente, "Guardar", COLOR_VERDE, guardar_cliente_ui).pack(side="left", padx=4)
    _boton_accion(accionesCliente, "Eliminar", COLOR_ROJO, eliminar_cliente_ui).pack(side="left", padx=4)
    _boton_accion(accionesCliente, "Limpiar", COLOR_GRIS, limpiar_cliente).pack(side="left", padx=4)
    tablaClientes.bind("<<TreeviewSelect>>", seleccionar_cliente)
    buscarCliente.bind("<KeyRelease>", cargar_clientes)

    # -- Arriendos --
    vistaArriendos = tk.Frame(contenido, bg=COLOR_FONDO)
    tk.Label(vistaArriendos, text="Gestión de Arriendos", font=("Arial", 16, "bold"),
             bg=COLOR_FONDO, fg=COLOR_TITULO_BG).pack(pady=(15, 12))
    formArriendo = tk.Frame(vistaArriendos, bg=COLOR_FONDO)
    formArriendo.pack(pady=5)
    tk.Label(formArriendo, text="Cliente", bg=COLOR_FONDO).grid(row=0, column=0, padx=7, pady=6, sticky="e")
    tk.Label(formArriendo, text="Vehículo disponible", bg=COLOR_FONDO).grid(row=1, column=0, padx=7, pady=6, sticky="e")
    tk.Label(formArriendo, text="Inicio (AAAA-MM-DD)", bg=COLOR_FONDO).grid(row=2, column=0, padx=7, pady=6, sticky="e")
    tk.Label(formArriendo, text="Término (AAAA-MM-DD)", bg=COLOR_FONDO).grid(row=3, column=0, padx=7, pady=6, sticky="e")
    clienteArriendo = ttk.Combobox(formArriendo, width=42, state="readonly")
    vehiculoArriendo = ttk.Combobox(formArriendo, width=42, state="readonly")
    inicioArriendo = tk.Entry(formArriendo, width=45)
    terminoArriendo = tk.Entry(formArriendo, width=45)
    for fila, campo in enumerate((clienteArriendo, vehiculoArriendo, inicioArriendo, terminoArriendo)):
        campo.grid(row=fila, column=1, padx=7, pady=6)
    inicioArriendo.insert(0, date.today().isoformat())
    terminoArriendo.insert(0, date.today().isoformat())
    mapaClientes, mapaVehiculos = {}, {}
    tablaArriendos = ttk.Treeview(vistaArriendos, columns=("Cliente", "Vehículo", "Inicio", "Término", "Diario", "Total", "Estado"), height=12)
    tablaArriendos.heading("#0", text="ID")
    tablaArriendos.column("#0", width=48, anchor="center")
    for columna, ancho in (("Cliente", 150), ("Vehículo", 140), ("Inicio", 90), ("Término", 90), ("Diario", 85), ("Total", 90), ("Estado", 85)):
        tablaArriendos.heading(columna, text=columna)
        tablaArriendos.column(columna, width=ancho, anchor="center")
    tablaArriendos.pack(padx=20, pady=10, fill="x")

    def cargar_arriendos():
        nonlocal mapaClientes, mapaVehiculos
        clientes = opciones_clientes()
        vehiculos = opciones_vehiculos_disponibles()
        mapaClientes = {f"{r[1]} — {r[2]}": r[0] for r in clientes}
        mapaVehiculos = {f"{r[1]} {r[2]} — ${float(r[3]):,.0f}/día": r[0] for r in vehiculos}
        clienteArriendo["values"] = list(mapaClientes)
        vehiculoArriendo["values"] = list(mapaVehiculos)
        tablaArriendos.delete(*tablaArriendos.get_children())
        for r in listar_arriendos():
            valores = list(r[1:])
            valores[4] = f"${float(valores[4]):,.0f}"
            valores[5] = f"${float(valores[5]):,.0f}"
            tablaArriendos.insert("", "end", text=r[0], values=valores)

    def registrar_arriendo_ui():
        if crear_arriendo(mapaClientes.get(clienteArriendo.get()), mapaVehiculos.get(vehiculoArriendo.get()),
                           inicioArriendo.get().strip(), terminoArriendo.get().strip()):
            clienteArriendo.set("")
            vehiculoArriendo.set("")
            cargar_arriendos()
            cargar_tabla()

    def finalizar_arriendo_ui():
        item = tablaArriendos.focus()
        if not item:
            messagebox.showwarning("Atención", "Seleccione un arriendo.")
        elif messagebox.askyesno("Confirmar", "¿Registrar la devolución del vehículo?") and finalizar_arriendo(int(tablaArriendos.item(item)["text"])):
            cargar_arriendos()
            cargar_tabla()

    accionesArriendo = tk.Frame(vistaArriendos, bg=COLOR_FONDO)
    accionesArriendo.pack(pady=3)
    _boton_accion(accionesArriendo, "Registrar", COLOR_VERDE, registrar_arriendo_ui).pack(side="left", padx=4)
    _boton_accion(accionesArriendo, "Finalizar", COLOR_AZUL, finalizar_arriendo_ui).pack(side="left", padx=4)
    _boton_accion(accionesArriendo, "Actualizar lista", COLOR_GRIS, cargar_arriendos).pack(side="left", padx=4)

    # -- Informes --
    vistaInformes = tk.Frame(contenido, bg=COLOR_FONDO)
    tk.Label(vistaInformes, text="Informes de la Agencia", font=("Arial", 16, "bold"),
             bg=COLOR_FONDO, fg=COLOR_TITULO_BG).pack(pady=(15, 12))
    kpiInforme = tk.Frame(vistaInformes, bg="#FFFFFF", relief="groove", bd=1)
    kpiInforme.pack(padx=30, pady=10, fill="x")
    lblInforme = tk.Label(kpiInforme, bg="#FFFFFF", fg=COLOR_TITULO_BG, font=("Arial", 11, "bold"), justify="left")
    lblInforme.pack(padx=25, pady=15, anchor="w")
    tk.Label(vistaInformes, text="Vehículos más arrendados", font=("Arial", 12, "bold"),
             bg=COLOR_FONDO, fg=COLOR_TITULO_BG).pack(pady=(12, 5))
    tablaInforme = ttk.Treeview(vistaInformes, columns=("Arriendos", "Ingresos"), height=7)
    tablaInforme.heading("#0", text="Vehículo")
    tablaInforme.heading("Arriendos", text="Cantidad")
    tablaInforme.heading("Ingresos", text="Ingresos")
    tablaInforme.column("#0", width=310)
    tablaInforme.column("Arriendos", width=120, anchor="center")
    tablaInforme.column("Ingresos", width=150, anchor="e")
    tablaInforme.pack(padx=30, pady=5)

    def cargar_informe():
        clientes, activos, finalizados, ingresos, ranking = obtener_informe()
        lblInforme.config(text=(f"Clientes registrados: {clientes}     Arriendos activos: {activos}\n"
                                 f"Arriendos finalizados: {finalizados}     Ingresos proyectados: ${ingresos:,.0f}"))
        tablaInforme.delete(*tablaInforme.get_children())
        for vehiculo, cantidad, total in ranking:
            tablaInforme.insert("", "end", text=vehiculo, values=(cantidad, f"${float(total):,.0f}"))
    _boton_accion(vistaInformes, "Actualizar informe", COLOR_AZUL, cargar_informe).pack(pady=15)

    def mostrar_modulo_vehiculos():
        activar_vista(vistaVehiculos, btnMenuVehiculos)
        cargar_tabla()

    def mostrar_clientes():
        activar_vista(vistaClientes, btnMenuClientes)
        cargar_clientes()

    def mostrar_arriendos():
        activar_vista(vistaArriendos, btnMenuArriendos)
        cargar_arriendos()

    def mostrar_informes():
        activar_vista(vistaInformes, btnMenuInformes)
        cargar_informe()

    btnMenuVehiculos.config(command=mostrar_modulo_vehiculos)
    btnMenuClientes.config(command=mostrar_clientes)
    btnMenuArriendos.config(command=mostrar_arriendos)
    btnMenuInformes.config(command=mostrar_informes)

    # =====================================
    # INICIO
    # =====================================

    mostrar_vista_previa("")
    cargar_tabla()

    ventana.mainloop()


if __name__ == "__main__":
    main()
