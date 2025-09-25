from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QComboBox, QMessageBox, QHBoxLayout, QSpacerItem, QSizePolicy
)
from PyQt5.QtCore import Qt
import datetime
from db_connection import create_connection
from gestionEvento import GestionEventoWindow
import eventoScript

# Variable global para guardar el evento activo
evento_activo_id = None

# ------------------------------------------
# Funciones de base de datos
# ------------------------------------------

def insertar_evento(nombre, fecha, lugar):
    """
    Inserta un nuevo evento en la base de datos y retorna el id.
    """
    connection = create_connection()
    if not connection:
        return None
    try:
        cursor = connection.cursor()
        query = "INSERT INTO evento (nombre, fecha, lugar) VALUES (?, ?, ?)"
        cursor.execute(query, (nombre, fecha, lugar))
        connection.commit()
        evento_id = cursor.lastrowid
        cursor.close()
        connection.close()
        return evento_id
    except Exception as e:
        print(f"Error al insertar evento: {e}")
        if cursor:
            cursor.close()
        if connection:
            connection.close()
        return None

def obtener_eventos():
    """
    Retorna todos los eventos existentes en la base de datos como lista de tuplas (id, nombre, fecha, lugar)
    """
    connection = create_connection()
    if not connection:
        return []
    try:
        cursor = connection.cursor()
        query = "SELECT id, nombre, fecha, lugar FROM evento ORDER BY fecha ASC"
        cursor.execute(query)
        eventos = cursor.fetchall()
        cursor.close()
        connection.close()
        return eventos
    except Exception as e:
        print(f"Error al obtener eventos: {e}")
        if cursor:
            cursor.close()
        if connection:
            connection.close()
        return []

# ==================================
# CREAR EVENTO
# ==================================
class CrearEventoWindow(QWidget):
    def __init__(self, parent_menu):
        super().__init__()
        self.parent_menu = parent_menu
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Crear Evento")
        self.resize(600, 500)
        self.setStyleSheet("background-color: #FEC200;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)

        # Encabezado
        header_layout = QHBoxLayout()
        title = QLabel("➕ Crear Evento")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: black;")
        header_layout.addWidget(title, alignment=Qt.AlignCenter)
        main_layout.addLayout(header_layout)

        # Contenedor blanco
        container = QWidget()
        container.setStyleSheet("""
            background-color: white;
            border-radius: 15px;
            padding: 30px;
        """)
        form_layout = QVBoxLayout(container)
        form_layout.setSpacing(20)

        # Campos
        self.nombre_input = QLineEdit()
        self.nombre_input.setPlaceholderText("Nombre del evento")
        self.estilizar_input(self.nombre_input)
        form_layout.addWidget(self.nombre_input)

        self.fecha_input = QLineEdit()
        self.fecha_input.setPlaceholderText("Fecha (AAAA-MM-DD)")
        self.estilizar_input(self.fecha_input)
        form_layout.addWidget(self.fecha_input)

        self.lugar_input = QLineEdit()
        self.lugar_input.setPlaceholderText("Lugar")
        self.estilizar_input(self.lugar_input)
        form_layout.addWidget(self.lugar_input)

        # Botones
        btn_layout = QHBoxLayout()

        self.crear_button = QPushButton("✅ Crear")
        self.crear_button.setStyleSheet(self.estilo_boton())
        self.crear_button.clicked.connect(self.crear_evento)
        btn_layout.addWidget(self.crear_button)

        self.volver_button = QPushButton("← Volver")
        self.volver_button.setStyleSheet(self.estilo_boton(gray=True))
        self.volver_button.clicked.connect(self.volver_menu)
        btn_layout.addWidget(self.volver_button)

        form_layout.addLayout(btn_layout)
        main_layout.addWidget(container, alignment=Qt.AlignCenter)

    def estilizar_input(self, input_field):
        input_field.setStyleSheet("""
            font-size: 18px;
            padding: 8px;
            border: 1px solid gray;
            border-radius: 6px;
        """)

    def estilo_boton(self, gray=False):
        if gray:
            return """
                QPushButton {
                    background-color: #555;
                    color: white;
                    font-size: 18px;
                    padding: 10px 20px;
                    border-radius: 10px;
                }
                QPushButton:hover { background-color: #333; }
            """
        return """
            QPushButton {
                background-color: #ED1B24;
                color: white;
                font-size: 18px;
                padding: 10px 20px;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #C81A1F; }
        """

    def volver_menu(self):
        from evento import MenuEventos
        self.close()
        self.menu = MenuEventos()
        self.menu.show()

    def crear_evento(self):
        nombre = self.nombre_input.text().strip()
        fecha = self.fecha_input.text().strip()
        lugar = self.lugar_input.text().strip()

        if not nombre or not fecha or not lugar:
            QMessageBox.warning(self, "Advertencia", "Todos los campos son obligatorios.")
            return

        try:
            datetime.datetime.strptime(fecha, "%Y-%m-%d")
        except ValueError:
            QMessageBox.warning(self, "Advertencia", "El formato de fecha debe ser AAAA-MM-DD.")
            return

        evento_id = eventoScript.insertar_evento(nombre, fecha, lugar)
        if evento_id:
            eventoScript.evento_activo_id = evento_id
            QMessageBox.information(self, "Éxito", f"Evento creado correctamente. ID: {evento_id}")
            self.close()
            self.gestion = GestionEventoWindow(evento_id)
            self.gestion.show()
        else:
            QMessageBox.critical(self, "Error", "No se pudo crear el evento.")


# ==================================
# SELECCIONAR EVENTO
# ==================================
class SeleccionarEventoWindow(QWidget):
    def __init__(self, parent_menu):
        super().__init__()
        self.parent_menu = parent_menu
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Seleccionar Evento")
        self.resize(600, 400)
        self.setStyleSheet("background-color: #FEC200;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)

        # Encabezado
        header_layout = QHBoxLayout()
        title = QLabel("📂 Seleccionar Evento")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: black;")
        header_layout.addWidget(title, alignment=Qt.AlignCenter)
        main_layout.addLayout(header_layout)

        # Contenedor blanco
        container = QWidget()
        container.setStyleSheet("""
            background-color: white;
            border-radius: 15px;
            padding: 30px;
        """)
        form_layout = QVBoxLayout(container)
        form_layout.setSpacing(20)

        self.combo_eventos = QComboBox()
        self.refrescar_eventos()
        self.estilizar_combo(self.combo_eventos)
        form_layout.addWidget(self.combo_eventos)

        # Botones
        btn_layout = QHBoxLayout()

        self.seleccionar_button = QPushButton("✅ Seleccionar")
        self.seleccionar_button.setStyleSheet(self.estilo_boton())
        self.seleccionar_button.clicked.connect(self.seleccionar_evento)
        btn_layout.addWidget(self.seleccionar_button)

        self.volver_button = QPushButton("← Volver")
        self.volver_button.setStyleSheet(self.estilo_boton(gray=True))
        self.volver_button.clicked.connect(self.volver_menu)
        btn_layout.addWidget(self.volver_button)

        form_layout.addLayout(btn_layout)
        main_layout.addWidget(container, alignment=Qt.AlignCenter)

    def estilizar_combo(self, combo):
        combo.setStyleSheet("""
            QComboBox {
                font-size: 18px;
                padding: 8px;
                border: 1px solid gray;
                border-radius: 6px;
                background-color: white;
            }
        """)

    def estilo_boton(self, gray=False):
        if gray:
            return """
                QPushButton {
                    background-color: #555;
                    color: white;
                    font-size: 18px;
                    padding: 10px 20px;
                    border-radius: 10px;
                }
                QPushButton:hover { background-color: #333; }
            """
        return """
            QPushButton {
                background-color: #ED1B24;
                color: white;
                font-size: 18px;
                padding: 10px 20px;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #C81A1F; }
        """

    def volver_menu(self):
        from evento import MenuEventos
        self.close()
        self.menu = MenuEventos()
        self.menu.show()

    def refrescar_eventos(self):
        eventos = eventoScript.obtener_eventos()
        self.combo_eventos.clear()
        self.eventos_mapping = {}
        for ev in eventos:
            display_text = f"{ev[1]} - {ev[2]} - {ev[3]}"
            self.eventos_mapping[display_text] = ev[0]
            self.combo_eventos.addItem(display_text)

    def seleccionar_evento(self):
        texto = self.combo_eventos.currentText()
        if texto:
            eventoScript.evento_activo_id = self.eventos_mapping[texto]
            self.gestion = GestionEventoWindow(eventoScript.evento_activo_id)
            self.gestion.show()
        else:
            QMessageBox.warning(self, "Advertencia", "No hay evento seleccionado.")
# ------------------------------------------
# Funciones para el menú principal
# ------------------------------------------

def abrir_crear_evento(menu_principal):
    ventana = CrearEventoWindow(menu_principal)
    ventana.show()

def abrir_seleccionar_evento(menu_principal):
    ventana = SeleccionarEventoWindow(menu_principal)
    ventana.show()
