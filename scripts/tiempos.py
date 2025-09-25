import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QComboBox, QHBoxLayout, QTableWidget, QMessageBox
)
from PyQt5.QtCore import Qt
from tiemposScript import (
    cargar_competidores, registrar_valores,
    cargar_tabla_por_categoria, recalcular_puestos
)
from gestionEvento import GestionEventoWindow


class RegistroTiempos(QWidget):
    def __init__(self, evento_id=None):
        super().__init__()
        self.evento_id = evento_id
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Registro de Tiempos ⏱️")
        self.resize(1000, 700)
        self.setStyleSheet("background-color: #FEC200;")

        main_layout = QVBoxLayout(self)

        # ----------------- ENCABEZADO -----------------
        header_layout = QHBoxLayout()

        self.back_button = QPushButton("⬅️ Volver")
        self.back_button.setStyleSheet(self.estilo_boton(mini=True))
        self.back_button.clicked.connect(self.on_back_click)
        header_layout.addWidget(self.back_button, alignment=Qt.AlignLeft)

        title = QLabel("🏇 Registro de Tiempos")
        title.setStyleSheet("font-size: 30px; font-weight: bold; color: black;")
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)

        header_layout.addStretch()
        main_layout.addLayout(header_layout)

        # ----------------- CONTENEDOR BLANCO -----------------
        container = QWidget()
        container.setStyleSheet("background-color: white; border-radius: 15px;")
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(15)
        container_layout.setContentsMargins(30, 30, 30, 30)

        # Categoría
        self.categoria = QComboBox()
        self.categoria.addItems([
            "📂 Selecciona una categoría",
            "🏆 Abierta",
            "🧑 Juvenil",
            "🧒 Infantil"
        ])
        self.categoria.currentIndexChanged.connect(self.on_categoria_change)
        self.estilizar_combobox(self.categoria)
        container_layout.addWidget(self.categoria)

        # Competidor
        self.competidor = QComboBox()
        self.estilizar_combobox(self.competidor)
        container_layout.addWidget(self.competidor)

        # Tiempo
        self.tiempo = QLineEdit()
        self.tiempo.setPlaceholderText("⏲️ Tiempo (ej: 12.34)")
        self.estilizar_input(self.tiempo)
        container_layout.addWidget(self.tiempo)

        # ----------------- BOTONES -----------------
        btn_layout = QHBoxLayout()

        self.registrar_button = QPushButton("✅ Registrar Tiempo")
        self.registrar_button.setStyleSheet(self.estilo_boton())
        self.registrar_button.clicked.connect(self.on_register_click)
        btn_layout.addWidget(self.registrar_button)

        self.recalcular_button = QPushButton("🔄 Recalcular Puestos")
        self.recalcular_button.setStyleSheet(self.estilo_boton())
        self.recalcular_button.clicked.connect(self.on_recalculate_click)
        btn_layout.addWidget(self.recalcular_button)

        container_layout.addLayout(btn_layout)

        # ----------------- TABLA (igual que antes) -----------------
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "👤 Competidor", "🐎 Caballo", "⏲️ Tiempo",
            "🥇 Puesto", "📊 División", "⭐ Puntos"
        ])
        self.tabla.setStyleSheet("""
            QTableWidget {
                font-size: 14px;
                gridline-color: #ccc;
                selection-background-color: #ED1B24;
                alternate-background-color: #f9f9f9;
            }
            QHeaderView::section {
                background-color: #ED1B24;
                color: white;
                font-size: 14px;
                padding: 6px;
            }
        """)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSortingEnabled(True)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)
        container_layout.addWidget(self.tabla)

        main_layout.addWidget(container)

    # ----------------- ESTILOS -----------------
    def estilo_boton(self, mini=False):
        if mini:
            return """
                QPushButton {
                    background-color: #ED1B24;
                    color: white;
                    font-size: 16px;
                    padding: 6px 12px;
                    border-radius: 8px;
                }
                QPushButton:hover { background-color: #C81A1F; }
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

    def estilizar_input(self, input_field):
        input_field.setStyleSheet("""
            font-size: 18px;
            padding: 8px;
            border: 1px solid gray;
            border-radius: 5px;
        """)

    def estilizar_combobox(self, combobox):
        combobox.setStyleSheet("""
            QComboBox {
                font-size: 18px;
                padding: 8px;
                border: 1px solid gray;
                border-radius: 5px;
                background-color: white;
            }
        """)

    # ----------------- FUNCIONES -----------------
    def on_back_click(self):
        self.close()
        self.gestion = GestionEventoWindow(evento_id=self.evento_id)
        self.gestion.show()

    def on_categoria_change(self):
        categoria = self.categoria.currentText()
        if not categoria.startswith("📂"):
            cargar_competidores(self.competidor, categoria.replace("🏆 ", "").replace("🧑 ", "").replace("🧒 ", ""))
            cargar_tabla_por_categoria(categoria.replace("🏆 ", "").replace("🧑 ", "").replace("🧒 ", ""), self.tabla)

    def on_register_click(self):
        competidor = self.competidor.currentText()
        tiempo = self.tiempo.text().strip()

        if not competidor or not tiempo:
            QMessageBox.warning(self, "⚠️ Error", "Seleccione un competidor y agregue un tiempo válido.")
            return

        ok = registrar_valores(competidor, tiempo, self.categoria.currentText().split(" ", 1)[-1])
        if ok:
            recalcular_puestos(self.categoria.currentText().split(" ", 1)[-1])
            cargar_tabla_por_categoria(self.categoria.currentText().split(" ", 1)[-1], self.tabla)
            QMessageBox.information(self, "✅ Éxito", "Tiempo registrado y puestos actualizados.")
            self.tiempo.clear()

    def on_recalculate_click(self):
        categoria = self.categoria.currentText()
        if categoria.startswith("📂"):
            QMessageBox.warning(self, "⚠️ Error", "Seleccione una categoría primero.")
            return

        recalcular_puestos(categoria.split(" ", 1)[-1])
        self.cargar_tabla()

    def cargar_tabla(self):
        categoria = self.categoria.currentText()
        if not categoria.startswith("📂"):
            cargar_tabla_por_categoria(categoria.split(" ", 1)[-1], self.tabla)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegistroTiempos()
    window.show()
    sys.exit(app.exec_())
