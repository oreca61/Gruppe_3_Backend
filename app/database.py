import json
import os
import sqlite3
from datetime import datetime, timezone

# Pfad zur Datenbankdatei, kann über die Umgebungsvariable DB_PATH geändert werden
DB_PATH = os.getenv("DB_PATH", "maps.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row   # Zeilen wie ein Dictionary lesen: row["name"]
    return connection


def init_db():
    connection = get_connection()
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS maps (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            created_at  TEXT    NOT NULL,
            source      TEXT    NOT NULL,
            frame       TEXT    NOT NULL,
            resolution  REAL    NOT NULL,
            width       INTEGER NOT NULL,
            height      INTEGER NOT NULL,
            origin_x    REAL    NOT NULL,
            origin_y    REAL    NOT NULL,
            origin_yaw  REAL    NOT NULL,
            data        TEXT    NOT NULL
        )
        """
    )
    connection.commit()
    connection.close()


def row_to_summary(row):
    # Wandelt eine Datenbankzeile in ein Dictionary OHNE Rasterdaten um
    return {
        "id": row["id"],
        "name": row["name"],
        "created_at": row["created_at"],
        "source": row["source"],
        "frame": row["frame"],
        "resolution": row["resolution"],
        "width": row["width"],
        "height": row["height"],
        "origin": {
            "x": row["origin_x"],
            "y": row["origin_y"],
            "yaw": row["origin_yaw"],
        },
    }


def row_to_detail(row):
    # Wie row_to_summary, aber MIT Rasterdaten
    result = row_to_summary(row)
    result["data"] = json.loads(row["data"])
    return result


def insert_map(new_map):
    # new_map ist ein MapCreate-Objekt aus models.py
    created_at = datetime.now(timezone.utc).isoformat()

    connection = get_connection()
    cursor = connection.execute(
        """
        INSERT INTO maps (name, created_at, source, frame, resolution, width, height,
                          origin_x, origin_y, origin_yaw, data)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            new_map.name,
            created_at,
            new_map.source,
            new_map.frame,
            new_map.resolution,
            new_map.width,
            new_map.height,
            new_map.origin.x,
            new_map.origin.y,
            new_map.origin.yaw,
            json.dumps(new_map.data),
        ),
    )
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()

    return get_map(new_id)


def list_maps():
    connection = get_connection()
    rows = connection.execute("SELECT * FROM maps ORDER BY id").fetchall()
    connection.close()

    result = []
    for row in rows:
        result.append(row_to_summary(row))
    return result


def get_map(map_id):
    connection = get_connection()
    row = connection.execute("SELECT * FROM maps WHERE id = ?", (map_id,)).fetchone()
    connection.close()

    if row is None:
        return None
    return row_to_detail(row)


def delete_map(map_id):
    # Gibt True zurück, wenn etwas gelöscht wurde, sonst False
    connection = get_connection()
    cursor = connection.execute("DELETE FROM maps WHERE id = ?", (map_id,))
    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()
    return deleted
