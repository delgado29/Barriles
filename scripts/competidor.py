import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QMessageBox, QLabel, QLineEdit, QPushButton, 
    QVBoxLayout, QComboBox, QHBoxLayout
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from competidorScript import registrar_competidor
from tiempos import RegistroTiempos
from gestionEvento import GestionEventoWindow   # para volver

class RegistroCompetidores(QWidget):
    def __init__(self, evento_id=None):
        super().__init__()
        self.evento_id = evento_id
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Registro de Competidores")
        self.resize(800, 600)
        self.setStyleSheet("background-color: #FEC200;")

        # Layout principal
        main_layout = QVBoxLayout(self)

        # Encabezado
        header_layout = QHBoxLayout()
        
        # Botón Volver
        self.back_button = QPushButton("← Volver")
        self.back_button.setStyleSheet("""
            QPushButton {
                background-color: #ED1B24;
                color: white;
                font-size: 16px;
                padding: 6px 12px;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #C81A1F; }
        """)
        self.back_button.clicked.connect(self.on_back_click)
        header_layout.addWidget(self.back_button, alignment=Qt.AlignLeft)

        # Logo
        base_path = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(base_path, '..', 'img', 'logo.png')
        logo = QLabel()
        pixmap_logo = QPixmap(logo_path).scaled(150, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo.setPixmap(pixmap_logo)
        header_layout.addWidget(logo, alignment=Qt.AlignRight)

        main_layout.addLayout(header_layout)

        # Contenedor blanco central
        container = QWidget()
        container.setStyleSheet("background-color: white; border-radius: 15px;")
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(15)
        container_layout.setContentsMargins(50, 30, 50, 30)

        # Título
        title = QLabel("Registro de Competidores")
        title.setStyleSheet("font-size: 28px; font-weight: bold;")
        title.setAlignment(Qt.AlignCenter)
        container_layout.addWidget(title)

        # Campos de entrada
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre")
        self.estilizar_input(self.nombre)
        container_layout.addWidget(self.nombre)

        self.caballo = QLineEdit()
        self.caballo.setPlaceholderText("Caballo")
        self.estilizar_input(self.caballo)
        container_layout.addWidget(self.caballo)

        self.lugar = QLineEdit()
        self.lugar.setPlaceholderText("Lugar")
        self.estilizar_input(self.lugar)
        container_layout.addWidget(self.lugar)

        self.categoria = QComboBox()
        self.categoria.addItems(["Selecciona una categoría", "Abierta", "Juvenil", "Infantil"])
        self.estilizar_combobox(self.categoria)
        container_layout.addWidget(self.categoria)


        # Botones finales
        btn_layout = QHBoxLayout()

        self.registrar_button = QPushButton("Registrar")
        self.registrar_button.setStyleSheet(self.estilo_boton())
        self.registrar_button.clicked.connect(self.on_register_click)
        btn_layout.addWidget(self.registrar_button)

        container_layout.addLayout(btn_layout)
        main_layout.addWidget(container)

    def estilo_boton(self):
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

    def on_register_click(self):
        nombre = self.nombre.text().strip()
        caballo = self.caballo.text().strip()
        lugar = self.lugar.text().strip()
        categoria = self.categoria.currentText()
        if not nombre or not caballo or not lugar or categoria.startswith("Selecciona"):
            QMessageBox.warning(self, "Error", "Por favor, complete todos los campos antes de registrar.")
            return

        # afiliado queda por default en "NO AFILIADO"
        registrar_competidor(nombre, caballo, lugar, categoria, "NO AFILIADO")

        # limpiar
        self.nombre.clear()
        self.caballo.clear()
        self.lugar.clear()
        self.categoria.setCurrentIndex(0)


    def on_back_click(self):
        self.close()
        self.gestion = GestionEventoWindow(evento_id=self.evento_id)
        self.gestion.show()

    def on_time_click(self):
        self.close()
        self.tiempos = RegistroTiempos()
        self.tiempos.show()

    def estilizar_input(self, input_field):
        input_field.setStyleSheet("""
            font-size: 20px;
            padding: 8px;
            border: 1px solid gray;
            border-radius: 5px;
        """)

    def estilizar_combobox(self, combobox):
        combobox.setStyleSheet("""
            QComboBox {
                font-size: 20px;
                padding: 8px;
                border: 1px solid gray;
                border-radius: 5px;
                background-color: white;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegistroCompetidores()
    window.show()
    sys.exit(app.exec_())
