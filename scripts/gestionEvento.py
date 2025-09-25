import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QMessageBox, QHBoxLayout
)
from PyQt5.QtCore import Qt
from db_connection import create_connection


class GestionEventoWindow(QWidget):
    def __init__(self, evento_id, parent_menu=None):
        super().__init__()
        self.evento_id = evento_id   # guardamos el id del evento activo
        self.parent_menu = parent_menu
        self.evento_nombre = self.obtener_nombre_evento()
        self.initUI()

    def obtener_nombre_evento(self):
        """Devuelve el nombre del evento según su ID."""
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT nombre FROM evento WHERE id = ?", (self.evento_id,))
        row = cursor.fetchone()
        cursor.close()
        connection.close()
        return row[0] if row else f"Evento {self.evento_id}"

    def initUI(self):
        self.setWindowTitle("Gestión del Evento")
        self.resize(700, 500)
        self.setStyleSheet("background-color: #FEC200;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignCenter)

        # Título dinámico con nombre del evento
        title = QLabel(f"📌 {self.evento_nombre}")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: black;")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        # Subtítulo
        subtitle = QLabel("Gestión del Evento")
        subtitle.setStyleSheet("font-size: 20px; color: #333;")
        subtitle.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(subtitle)

        # Contenedor de botones
        container = QWidget()
        container.setStyleSheet("""
            background-color: white;
            border-radius: 15px;
            padding: 40px;
        """)
        layout = QVBoxLayout(container)
        layout.setSpacing(25)
        layout.setAlignment(Qt.AlignCenter)

        # Botón: Registrar Competidores
        self.btn_competidores = QPushButton("🏇 Registrar Competidores", self)
        self.estilizar_boton(self.btn_competidores)
        self.btn_competidores.clicked.connect(self.abrir_competidores)
        layout.addWidget(self.btn_competidores)

        # Botón: Registrar Tiempos
        self.btn_tiempos = QPushButton("⏱️ Registrar Tiempos", self)
        self.estilizar_boton(self.btn_tiempos)
        self.btn_tiempos.clicked.connect(self.abrir_tiempos)
        layout.addWidget(self.btn_tiempos)

        # Botón: Volver al menú principal
        self.btn_volver = QPushButton("← Volver al menú principal", self)
        self.estilizar_boton(self.btn_volver, gray=True)
        self.btn_volver.clicked.connect(self.volver_menu)
        layout.addWidget(self.btn_volver)

        main_layout.addWidget(container, alignment=Qt.AlignCenter)

    def estilizar_boton(self, boton, gray=False):
        if gray:
            boton.setStyleSheet("""
                QPushButton {
                    background-color: #555;
                    color: white;
                    font-size: 20px;
                    padding: 12px 24px;
                    border-radius: 10px;
                }
                QPushButton:hover { background-color: #333; }
            """)
        else:
            boton.setStyleSheet("""
                QPushButton {
                    background-color: #ED1B24;
                    color: white;
                    font-size: 20px;
                    padding: 12px 24px;
                    border-radius: 10px;
                }
                QPushButton:hover { background-color: #C81A1F; }
            """)

    def abrir_competidores(self):
        from competidor import RegistroCompetidores
        self.ventana_comp = RegistroCompetidores(evento_id=self.evento_id)
        self.ventana_comp.show()
        self.close()

    def abrir_tiempos(self):
        from tiempos import RegistroTiempos
        self.ventana_tiempos = RegistroTiempos(evento_id=self.evento_id)
        self.ventana_tiempos.show()
        self.close()

    def volver_menu(self):
        from evento import MenuEventos
        reply = QMessageBox.question(
            self, "Confirmar", "¿Seguro que quieres volver al menú principal?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.close()
            self.menu = MenuEventos()
            self.menu.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GestionEventoWindow(evento_id=1)  # ejemplo rápido
    window.show()
    sys.exit(app.exec_())
