"""Proceso independiente de Streamlit: python -m reclamos.worker."""
import logging
import os
from pathlib import Path
import signal
import threading
import uuid

from reclamos.automation import stop_worker, worker_tick
from reclamos.store import initialize


def main():
    """Mantiene latidos breves y permite terminar sin borrar datos."""
    path = Path(os.environ.get("RECLAMOS_DB", str(Path(__file__).resolve().parents[1] / "data/reclamos.db")))
    stop = threading.Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: stop.set())
    owner = uuid.uuid4().hex
    initialize(path)
    try:
        while not stop.is_set():
            try:
                worker_tick(path, owner)
            except Exception:
                logging.error("Falló una tarea automática. Revisa Ejecuciones; se volverá a comprobar el servicio.")
                stop.wait(5)
            stop.wait(1)
    finally:
        stop_worker(path, owner)


if __name__ == "__main__":
    main()
