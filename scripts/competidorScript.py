from db_connection import create_connection
from PyQt5.QtWidgets import QMessageBox
import eventoScript

def registrar_competidor(nombre, caballo, lugar, categoria, afiliado="NO AFILIADO"):
    connection = create_connection()
    if not connection:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO competidores_evento (evento_id, nombre, caballo, lugar, categoria, afiliado)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (eventoScript.evento_activo_id, nombre, caballo, lugar, categoria, afiliado))
        connection.commit()
        cursor.close()
        connection.close()
        QMessageBox.information(None, "Éxito", f"Competidor {nombre} registrado correctamente.")
        return True
    except Exception as e:
        QMessageBox.critical(None, "Error", f"No se pudo registrar competidor: {e}")
        return False

