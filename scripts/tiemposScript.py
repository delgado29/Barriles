from db_connection import create_connection
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
import eventoScript


def calcular_division(tiempo, mejor_tiempo):
    """Asigna división según diferencia con el mejor tiempo."""
    if tiempo is None or tiempo <= 0:
        return "Sin división"
    diferencia = tiempo - mejor_tiempo
    if diferencia <= 0:
        return "1ra División"
    elif diferencia <= 0.5:
        return "2da División"
    elif diferencia <= 1.5:
        return "3ra División"
    elif diferencia <= 3.0:
        return "4ta División"
    else:
        return "5ta División"


def recalcular_puestos(categoria):
    evt = eventoScript.evento_activo_id
    con = create_connection()
    if not con:
        return

    try:
        cur = con.cursor()

        # Paso 1: resetear todos los resultados
        cur.execute("""
            UPDATE resultados
            SET puesto = NULL, puntos = NULL, division = 'Sin división'
            WHERE evento_id = ?
              AND competidor_evento_id IN (
                  SELECT id FROM competidores_evento
                  WHERE evento_id = ? AND categoria = ?
              )
        """, (evt, evt, categoria))

        # Paso 2: obtener tiempos válidos
        cur.execute("""
            SELECT c.id, r.tiempo
            FROM competidores_evento c
            JOIN resultados r ON c.id = r.competidor_evento_id
            WHERE c.categoria = ? AND c.evento_id = ?
              AND r.tiempo IS NOT NULL AND r.tiempo > 0
            ORDER BY r.tiempo ASC
        """, (categoria, evt))
        filas = cur.fetchall()

        if not filas:
            con.commit()
            cur.close()
            con.close()
            return

        mejor = filas[0][1]

        # Paso 3: asignar puesto global y división
        puestos_globales = {}
        for puesto_global, (comp_id, t) in enumerate(filas, start=1):
            div = calcular_division(t, mejor)
            puestos_globales[comp_id] = (puesto_global, t, div)
            cur.execute("""
                UPDATE resultados
                SET puesto = ?, division = ?
                WHERE competidor_evento_id = ? AND evento_id = ?
            """, (puesto_global, div, comp_id, evt))

        # Paso 4: asignar puntos dentro de cada división (sin tocar puesto)
        divisiones = {}
        for comp_id, (puesto_global, t, div) in puestos_globales.items():
            divisiones.setdefault(div, []).append((comp_id, t))

        for div, comps in divisiones.items():
            comps.sort(key=lambda x: x[1])  # ordenar por tiempo ascendente
            for puesto_div, (comp_id, t) in enumerate(comps, start=1):
                puntos = max(7 - puesto_div, 1)  # 6→1 por división
                cur.execute("""
                    UPDATE resultados
                    SET puntos = ?
                    WHERE competidor_evento_id = ? AND evento_id = ?
                """, (puntos, comp_id, evt))

        con.commit()
        cur.close()
        con.close()

    except Exception as e:
        try:
            con.rollback()
        except:
            pass
        QMessageBox.critical(None, "Error", f"No se pudo recalcular puestos/divisiones: {e}")


def actualizar_competidores_por_categoria(categoria_seleccionada, combobox_competidor):
    if categoria_seleccionada == "Selecciona una categoría":
        combobox_competidor.clear()
        combobox_competidor.addItem("Selecciona un competidor")
        return

    connection = create_connection()
    if not connection:
        QMessageBox.critical(None, "Error de conexión", "No se pudo conectar a la base de datos.")
        return

    try:
        cursor = connection.cursor()
        query = "SELECT nombre, caballo FROM competidores_evento WHERE categoria = ?"
        cursor.execute(query, (categoria_seleccionada,))
        competidores = cursor.fetchall()
        connection.close()

        combobox_competidor.clear()
        combobox_competidor.addItem("Selecciona un competidor")
        for competidor in competidores:
            competidor_texto = f"{competidor[0]} - {competidor[1]}"
            combobox_competidor.addItem(competidor_texto)

    except Exception as e:
        QMessageBox.critical(None, "Error en la consulta", f"Error al cargar los competidores: {e}")



def cargar_competidores(combobox, categoria):
    connection = create_connection()
    if not connection:
        return

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT nombre 
            FROM competidores_evento 
            WHERE categoria = ? AND evento_id = ?
            ORDER BY nombre ASC
        """, (categoria, eventoScript.evento_activo_id))
        competidores = cursor.fetchall()

        combobox.clear()
        for comp in competidores:
            combobox.addItem(comp[0])

        cursor.close()
        connection.close()
    except Exception as e:
        QMessageBox.critical(None, "Error", f"No se pudieron cargar competidores: {e}")



def verificar_afiliacion(competidor_seleccionado, puntos_input):
    if not competidor_seleccionado or competidor_seleccionado == "Selecciona un competidor":
        puntos_input.setEnabled(False)
        puntos_input.setText("")
        return

    nombre_competidor = competidor_seleccionado.split(" (")[0]

    connection = create_connection()
    if not connection:
        QMessageBox.critical(None, "Error de conexión", "No se pudo conectar a la base de datos.")
        return

    try:
        cursor = connection.cursor()
        query = "SELECT afiliado FROM competidores_evento WHERE nombre = ?"
        cursor.execute(query, (nombre_competidor,))
        resultado = cursor.fetchone()
        cursor.close()
        connection.close()

        if resultado and resultado[0] == "NO AFILIADO":
            puntos_input.setEnabled(False)
            puntos_input.setText("NO AFILIADO")
        else:
            puntos_input.setEnabled(True)
            puntos_input.setText("")
    except Exception as e:
        QMessageBox.critical(None, "Error", f"Error al verificar la afiliación: {e}")

# -------------------
# Funciones corregidas para trabajar con `resultados`
# -------------------
def cargar_tabla_por_categoria(categoria, tabla):
    con = create_connection()
    if not con:
        return
    try:
        cur = con.cursor()
        cur.execute("""
            SELECT c.nombre, c.caballo, r.tiempo, r.puesto, r.division, r.puntos
            FROM competidores_evento c
            LEFT JOIN resultados r
              ON c.id = r.competidor_evento_id AND r.evento_id = c.evento_id
            WHERE c.categoria = ? AND c.evento_id = ?
            ORDER BY 
                CASE WHEN r.tiempo IS NULL OR r.tiempo <= 0 THEN 1 ELSE 0 END,
                CASE r.division
                    WHEN '1ra División' THEN 1
                    WHEN '2da División' THEN 2
                    WHEN '3ra División' THEN 3
                    WHEN '4ta División' THEN 4
                    WHEN '5ta División' THEN 5
                    ELSE 6
                END,
                r.puesto ASC
        """, (categoria, eventoScript.evento_activo_id))

        rows = cur.fetchall()

        tabla.setRowCount(0)
        tabla.setColumnCount(6)
        tabla.setHorizontalHeaderLabels([
            "Competidor", "Caballo", "Tiempo", "Puesto", "División", "Puntos"
        ])

        for r, data in enumerate(rows):
            tabla.insertRow(r)
            for c, val in enumerate(data):
                tabla.setItem(r, c, QTableWidgetItem("" if val is None else str(val)))

        cur.close()
        con.close()
    except Exception as e:
        QMessageBox.critical(None, "Error", f"No se pudo cargar la tabla: {e}")



def registrar_valores(competidor, tiempo, categoria, evento_id=None):
    if not evento_id:
        evento_id = eventoScript.evento_activo_id

    # Validar número
    try:
        t = float(tiempo)
    except Exception:
        QMessageBox.critical(None, "Error", "El tiempo debe ser un número (ej: 12.34).")
        return False

    con = create_connection()
    if not con:
        return False

    try:
        cur = con.cursor()

        # Buscar competidor por nombre + categoría + evento
        cur.execute("""
            SELECT id FROM competidores_evento
            WHERE nombre = ? AND categoria = ? AND evento_id = ?
        """, (competidor, categoria, evento_id))
        row = cur.fetchone()
        if not row:
            QMessageBox.critical(None, "Error", "No se encontró el competidor en esta categoría y evento.")
            return False

        comp_id = row[0]

        # ¿Ya tiene fila en resultados?
        cur.execute("""
            SELECT id FROM resultados
            WHERE competidor_evento_id = ? AND evento_id = ?
        """, (comp_id, evento_id))
        existe = cur.fetchone()

        if existe:
            cur.execute("""
                UPDATE resultados
                SET tiempo = ?, puesto = NULL, puntos = NULL, division = NULL
                WHERE competidor_evento_id = ? AND evento_id = ?
            """, (t, comp_id, evento_id))
        else:
            cur.execute("""
                INSERT INTO resultados (competidor_evento_id, tiempo, puesto, puntos, division, evento_id)
                VALUES (?, ?, NULL, NULL, NULL, ?)
            """, (comp_id, t, evento_id))

        con.commit()
        cur.close()
        con.close()

        # Recalcular inmediatamente
        recalcular_puestos(categoria)
        return True

    except Exception as e:
        try:
            con.rollback()
        except:
            pass
        QMessageBox.critical(None, "Error", f"No se pudo registrar el tiempo: {e}")
        return False
  