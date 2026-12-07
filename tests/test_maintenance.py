"""Exportacion consistente y de solo lectura de SQLite."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from reclamos.maintenance import backup_database, inspect_database
from reclamos.store import connect, initialize, register


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "reclamos.db"
        initialize(self.path)
        register(self.path, "CLI-PRUEBA", "PED-PRUEBA", "Mouse", "El mouse no funciona al conectarlo.")

    def test_backup_captures_wal_and_does_not_modify_source_or_overwrite(self):
        writer = sqlite3.connect(self.path)
        try:
            writer.execute("PRAGMA journal_mode=WAL")
            writer.execute("UPDATE reclamos SET descripcion=? WHERE id=1", ("Última gestión confirmada en WAL.",))
            writer.commit()
            snapshot = self.path.parent / "vista.db"
            result = backup_database(self.path, snapshot)
            self.assertEqual(result["registros"]["reclamos"], 1)
            with closing(sqlite3.connect(snapshot)) as db:
                self.assertEqual(db.execute("SELECT descripcion FROM reclamos").fetchone()[0], "Última gestión confirmada en WAL.")
            self.assertEqual(inspect_database(snapshot), inspect_database(self.path))
            with self.assertRaises(ValueError):
                backup_database(self.path, snapshot)
            with self.assertRaises(ValueError):
                backup_database(self.path, self.path)
        finally:
            writer.close()

    def test_missing_source_is_not_created(self):
        missing = self.path.parent / "inexistente.db"
        destination = self.path.parent / "copia.db"
        with self.assertRaises(FileNotFoundError):
            backup_database(missing, destination)
        self.assertFalse(missing.exists())
        self.assertFalse(destination.exists())

    def test_corrupt_source_does_not_publish_a_copy(self):
        source = self.path.parent / "invalida.db"
        source.write_bytes(b"Este archivo no es una base SQLite.")
        destination = self.path.parent / "copia.db"
        with self.assertRaises(sqlite3.DatabaseError):
            backup_database(source, destination)
        self.assertFalse(destination.exists())
        self.assertFalse(list(self.path.parent.glob("*.tmp")))
