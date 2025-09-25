import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QMessageBox, QTableWidget, QTableWidgetItem
)
from PyQt5.QtCore import Qt
from db_connection import create_connection
import eventoScript


# ==========================
# REGISTRAR AFILIADO
# ==========================
class RegistrarAfiliadoWindow(QWidget):
    def __init__(self, parent_menu=None):
        super().__init__()
        self.parent_menu = parent_menu
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Registrar Afiliado")
        self.resize(600, 450)
        self.setStyleSheet("background-color: #FEC200;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)

        # ----------------- ENCABEZADO -----------------
        title = QLabel("📝 Registrar / Renovar Afiliado")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: black;")
        main_layout.addWidget(title)

        container = QWidget()
        container.setStyleSheet("background-color: white; border-radius: 15px;")
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(15)
        container_layout.setContentsMargins(30, 30, 30, 30)

        # Selección de competidor
        self.combo_competidor = QComboBox()
        self.cargar_competidores()
        self.estilizar_combobox(self.combo_competidor)
        container_layout.addWidget(self.combo_competidor)

        # Año de afiliación
        self.input_anio = QLineEdit()
        self.input_anio.setPlaceholderText("📅 Año de afiliación (ej: 2025)")
        self.estilizar_input(self.input_anio)
        container_layout.addWidget(self.input_anio)

        # Pago
        self.input_pago = QLineEdit()
        self.input_pago.setPlaceholderText("💵 Pago (ej: 500.00)")
        self.estilizar_input(self.input_pago)
        container_layout.addWidget(self.input_pago)

        # Referencia de pago
        self.input_referencia = QLineEdit()
        self.input_referencia.setPlaceholderText("🔖 Referencia de pago")
        self.estilizar_input(self.input_referencia)
        container_layout.addWidget(self.input_referencia)

        # Botones
        btn_layout = QHBoxLayout()

        btn_registrar = QPushButton("✅ Registrar Afiliación")
        btn_registrar.setStyleSheet(self.estilo_boton())
        btn_registrar.clicked.connect(self.registrar_afiliado)
        btn_layout.addWidget(btn_registrar)

        btn_volver = QPushButton("⬅️ Volver")
        btn_volver.setStyleSheet(self.estilo_boton())
        btn_volver.clicked.connect(self.volver_menu)
        btn_layout.addWidget(btn_volver)

        container_layout.addLayout(btn_layout)
        main_layout.addWidget(container)

    # ----------------- ESTILOS -----------------
    def estilo_boton(self):
        return """
            QPushButton {
                background-color: #ED1B24;
                color: white;
                font-size: 16px;
                padding: 10px 20px;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #C81A1F; }
        """

    def estilizar_input(self, input_field):
        input_field.setStyleSheet("""
            font-size: 16px;
            padding: 8px;
            border: 1px solid gray;
            border-radius: 6px;
        """)

    def estilizar_combobox(self, combobox):
        combobox.setStyleSheet("""
            QComboBox {
                font-size: 16px;
                padding: 8px;
                border: 1px solid gray;
                border-radius: 6px;
                background-color: white;
            }
        """)

    # ----------------- FUNCIONES -----------------
    def cargar_competidores(self):
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id, nombre FROM competidores_evento ORDER BY nombre ASC")
        competidores = cursor.fetchall()
        cursor.close()
        connection.close()

        self.combo_competidor.clear()
        self.mapping = {}
        for comp in competidores:
            display = f"{comp[1]} (ID {comp[0]})"
            self.combo_competidor.addItem(display)
            self.mapping[display] = comp[0]

    def registrar_afiliado(self):
        display = self.combo_competidor.currentText()
        competidor_id = self.mapping.get(display)
        anio = self.input_anio.text().strip()
        pago = self.input_pago.text().strip()
        referencia = self.input_referencia.text().strip()

        if not competidor_id or not anio:
            QMessageBox.warning(self, "⚠️ Error", "Debe seleccionar competidor y año.")
            return

        connection = create_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                INSERT INTO afiliados (competidor_id, anio, pago, referencia_pago, estado)
                VALUES (?, ?, ?, ?, 'AFILIADO')
            """, (competidor_id, anio, pago or None, referencia or None))
            connection.commit()
            QMessageBox.information(self, "✅ Éxito", "Afiliación registrada correctamente.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo registrar la afiliación: {e}")
        finally:
            cursor.close()
            connection.close()

    def volver_menu(self):
        from evento import MenuEventos
        self.close()
        self.menu = MenuEventos()
        self.menu.show()


# ==========================
# GESTIONAR AFILIADOS
# ==========================
class GestionarAfiliadosWindow(QWidget):
    def __init__(self, parent_menu=None):
        super().__init__()
        self.parent_menu = parent_menu
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Gestionar Afiliados")
        self.resize(900, 550)
        self.setStyleSheet("background-color: #FEC200;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)

        # ----------------- ENCABEZADO -----------------
        title = QLabel("📋 Lista de Afiliados")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: black;")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        # Contenedor blanco
        container = QWidget()
        container.setStyleSheet("background-color: white; border-radius: 15px;")
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(15)
        container_layout.setContentsMargins(20, 20, 20, 20)

        # Selector de año
        self.combo_anio = QComboBox()
        self.combo_anio.addItems(["Todos"] + [str(y) for y in range(2023, 2031)])
        self.combo_anio.currentIndexChanged.connect(self.cargar_afiliados)
        self.estilizar_combobox(self.combo_anio)
        container_layout.addWidget(self.combo_anio)

        # Tabla de afiliados
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels(
            ["ID", "👤 Nombre", "📅 Año", "💵 Pago", "🔖 Referencia", "📌 Estado"]
        )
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
        container_layout.addWidget(self.tabla)

        # Botón volver
        btn_volver = QPushButton("⬅️ Volver")
        btn_volver.setStyleSheet(self.estilo_boton())
        btn_volver.clicked.connect(self.volver_menu)
        container_layout.addWidget(btn_volver)

        main_layout.addWidget(container)

        self.cargar_afiliados()

    # ----------------- ESTILOS -----------------
    def estilo_boton(self):
        return """
            QPushButton {
                background-color: #ED1B24;
                color: white;
                font-size: 16px;
                padding: 10px 20px;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #C81A1F; }
        """

    def estilizar_combobox(self, combobox):
        combobox.setStyleSheet("""
            QComboBox {
                font-size: 16px;
                padding: 8px;
                border: 1px solid gray;
                border-radius: 6px;
                background-color: white;
            }
        """)

    # ----------------- FUNCIONES -----------------
    def cargar_afiliados(self):
        anio = self.combo_anio.currentText()

        connection = create_connection()
        cursor = connection.cursor()

        query = """
            SELECT a.id, c.nombre, a.anio, a.pago, a.referencia_pago, a.estado
            FROM afiliados a
            JOIN competidores_evento c ON a.competidor_id = c.id
        """
        params = ()

        if anio != "Todos":
            query += " WHERE a.anio = ?"
            params = (anio,)

        query += " ORDER BY a.anio DESC, c.nombre ASC"

        cursor.execute(query, params)
        afiliados = cursor.fetchall()
        cursor.close()
        connection.close()

        self.tabla.setRowCount(0)

        for row_num, row_data in enumerate(afiliados):
            self.tabla.insertRow(row_num)
            for col_num, value in enumerate(row_data):
                self.tabla.setItem(row_num, col_num, QTableWidgetItem(str(value)))

    def volver_menu(self):
        from evento import MenuEventos
        self.close()
        self.menu = MenuEventos()
        self.menu.show()


# ==========================
# TEST LOCAL
# ==========================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    #window = RegistrarAfiliadoWindow()
    window = GestionarAfiliadosWindow()
    window.show()
    sys.exit(app.exec_())
