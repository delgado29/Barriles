import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QSpacerItem, QSizePolicy
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt


class MenuEventos(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Sistema de Carreras de Barriles")
        self.resize(400, 600)
        self.setStyleSheet("background-color: #FEC200;")

        base_path = os.path.dirname(os.path.abspath(__file__))

        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)

        # Encabezado con logo + título
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 10, 10, 10)

        # Logo
        logo_path = os.path.join(base_path, '..', 'img', 'logo.png')
        logo_label = QLabel()
        pixmap = QPixmap(logo_path).scaled(160, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        header_layout.addWidget(logo_label, alignment=Qt.AlignLeft)

        # Espaciador a la derecha
        header_layout.addSpacerItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        main_layout.addLayout(header_layout)

        # Contenedor central
        container = QWidget()
        container.setStyleSheet("""
            background-color: white;
            border-radius: 20px;
            padding: 40px;
        """)
        layout = QVBoxLayout(container)
        layout.setSpacing(35)
        layout.setAlignment(Qt.AlignCenter)

        # Botones principales
        self.btn_crear = QPushButton("➕ Crear Evento")
        self.estilizar_boton(self.btn_crear)
        layout.addWidget(self.btn_crear)

        self.btn_seleccionar = QPushButton("📂 Seleccionar Evento")
        self.estilizar_boton(self.btn_seleccionar)
        layout.addWidget(self.btn_seleccionar)

        self.btn_registrar_afiliado = QPushButton("📝 Registrar Afiliado")
        self.estilizar_boton(self.btn_registrar_afiliado)
        layout.addWidget(self.btn_registrar_afiliado)

        self.btn_gestionar_afiliado = QPushButton("👥 Gestionar Afiliados")
        self.estilizar_boton(self.btn_gestionar_afiliado)
        layout.addWidget(self.btn_gestionar_afiliado)

        main_layout.addWidget(container, alignment=Qt.AlignCenter)

        # Botón salir
        self.btn_salir = QPushButton("❌ Salir")
        self.btn_salir.setStyleSheet("""
            QPushButton {
                background-color: #444;
                color: white;
                font-size: 18px;
                padding: 10px 20px;
                border-radius: 10px;
            }
            QPushButton:hover { background-color: #222; }
        """)
        self.btn_salir.clicked.connect(self.close)
        main_layout.addWidget(self.btn_salir, alignment=Qt.AlignRight)

        # Conexiones
        self.btn_crear.clicked.connect(self.crear_evento)
        self.btn_seleccionar.clicked.connect(self.seleccionar_evento)
        self.btn_registrar_afiliado.clicked.connect(self.registrar_afiliado)
        self.btn_gestionar_afiliado.clicked.connect(self.gestionar_afiliado)

    def estilizar_boton(self, boton):
        boton.setStyleSheet("""
            QPushButton {
                background-color: #ED1B24;
                color: white;
                font-size: 22px;
                padding: 15px 30px;
                border-radius: 12px;
            }
            QPushButton:hover {
                background-color: #C81A1F;
            }
        """)
        boton.setMinimumHeight(55)
        boton.setMinimumWidth(300)

    # Funciones para abrir ventanas
    def crear_evento(self):
        from eventoScript import CrearEventoWindow
        self.ventana_crear = CrearEventoWindow(self)
        self.ventana_crear.show()
        self.close()

    def seleccionar_evento(self):
        from eventoScript import SeleccionarEventoWindow
        self.ventana_seleccionar = SeleccionarEventoWindow(self)
        self.ventana_seleccionar.show()
        self.close()

    def registrar_afiliado(self):
        from afiliados import RegistrarAfiliadoWindow
        self.ventana_afiliado = RegistrarAfiliadoWindow(self)
        self.ventana_afiliado.show()
        self.close()

    def gestionar_afiliado(self):
        from afiliados import GestionarAfiliadosWindow
        self.ventana_gestion_afiliados = GestionarAfiliadosWindow(self)
        self.ventana_gestion_afiliados.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MenuEventos()
    window.show()
    sys.exit(app.exec_())
