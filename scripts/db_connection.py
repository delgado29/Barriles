import sqlite3

DB_NAME = "carrera_barriles.db"

TABLES = {}
TABLES['evento'] = (
    """
    CREATE TABLE IF NOT EXISTS evento (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        fecha DATE NOT NULL,
        lugar TEXT NOT NULL
    )
    """
)

TABLES['afiliados'] = (
    """
    CREATE TABLE IF NOT EXISTS afiliados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        competidor_id INTEGER NOT NULL,
        anio INTEGER NOT NULL,
        pago REAL,
        referencia_pago TEXT,
        estado TEXT DEFAULT 'AFILIADO', -- podría ser AFILIADO / NO AFILIADO
        fecha_registro DATE DEFAULT CURRENT_DATE,
        FOREIGN KEY (competidor_id) REFERENCES competidores_evento(id)
            ON DELETE CASCADE
    )
    """
)

TABLES['competidores_evento'] = (
    """
    CREATE TABLE IF NOT EXISTS competidores_evento (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        evento_id INTEGER,
        afiliado_id INTEGER NULL,
        nombre TEXT NOT NULL,
        caballo TEXT,
        lugar TEXT,
        categoria TEXT,
        afiliado TEXT DEFAULT 'NO AFILIADO',
        FOREIGN KEY (evento_id) REFERENCES evento(id)
            ON DELETE CASCADE,
        FOREIGN KEY (afiliado_id) REFERENCES afiliados(id)
            ON DELETE SET NULL
    )
    """
)


TABLES['resultados'] = (
    """
    CREATE TABLE IF NOT EXISTS resultados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        competidor_evento_id INTEGER,
        tiempo REAL,
        puntos INTEGER,
        puesto INTEGER,
        division TEXT,              -- Nueva columna para guardar división
        evento_id INTEGER,
        FOREIGN KEY (competidor_evento_id) REFERENCES competidores_evento(id)
            ON DELETE CASCADE,
        FOREIGN KEY (evento_id) REFERENCES evento(id)
            ON DELETE CASCADE
    )
    """
)



def create_connection():
    """Conecta a SQLite, crea la BD y las tablas si no existen."""
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    # Crear tablas
    for table_name, table_sql in TABLES.items():
        cursor.execute(table_sql)
        print(f"Tabla '{table_name}' verificada/creada.")

    connection.commit()
    print("✅ Conexión y creación de tablas exitosa")
    return connection


if __name__ == "__main__":
    create_connection()
