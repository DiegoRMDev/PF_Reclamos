"""Consulta y exportacion consistente de SQLite sin modificar los datos de negocio."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import uuid


TABLES = ("respuestas_ia", "revisiones_motivos", "analisis_ia", "historial", "alertas",
          "ejecuciones", "reportes", "recurrencias_ia", "reclamos", "configuracion", "servicio_automatico")


def readonly(path):
    """Abre la fuente sin crear una base inexistente ni ejecutar migraciones."""
    path = Path(path).resolve(strict=True)
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=10)


def inspect_database(path):
    """Devuelve conteos y comprueba la integridad de una copia o base existente."""
    db = readonly(path)
    try:
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("La comprobación de integridad de SQLite no fue satisfactoria.")
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("La base contiene relaciones inconsistentes.")
        existing = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        return {name: db.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
                for name in TABLES if name in existing}
    finally:
        db.close()


def backup_database(source, destination):
    """Usa la API backup para incluir los datos confirmados del WAL sin copiar archivos crudos."""
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve()
    if source == destination or destination.exists():
        raise ValueError("La copia debe tener una ruta nueva, distinta de la base original.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + "." + uuid.uuid4().hex + ".tmp")
    original = readonly(source)
    copy = None
    try:
        copy = sqlite3.connect(temporary)
        original.backup(copy)
        copy.execute("PRAGMA journal_mode=DELETE")
        copy.close()
        copy = None
        counts = inspect_database(temporary)
        # Publica la copia completa sin sobrescribir una ruta creada por otra operación.
        os.link(temporary, destination)
        return {"archivo": str(destination), "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
                "registros": counts}
    finally:
        if copy is not None:
            copy.close()
        original.close()
        if temporary.exists():
            temporary.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("export", "inspect"))
    parser.add_argument("--db", default=os.environ.get("RECLAMOS_DB", "data/reclamos.db"))
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        if args.accion == "export":
            if not args.output:
                parser.error("export requiere --output")
            result = backup_database(args.db, args.output)
        else:
            result = inspect_database(args.db)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, str(error) + "\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
