"""Runs the REAL companion server on a temporary database, for the Swift interop test."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from app.services import auth, companion, masters                      # noqa: E402
from app.services.companion_server import CompanionServer              # noqa: E402

db = auth.register(Path(tempfile.mkdtemp()), "Test Shop", "Road", "03001234567", "a@b.com",
                   None, "admin", "secret123", "secret123")
masters.add_party(db, "customer", "Ali", phone="03001112222", opening_balance=12500)
pairing = companion.Pairing()
pairing.code, pairing.until = "123456", 1e12

# one thread for everything that touches the database (main), as the Windows window does
import queue, threading                                                # noqa: E402,E401
jobs = queue.Queue()


def run(job):
    if threading.current_thread() is threading.main_thread():
        return job()
    box = {"done": threading.Event()}
    jobs.put((job, box))
    box["done"].wait(10)
    if "error" in box:
        raise box["error"]
    return box["result"]


server = CompanionServer(run, lambda: db, pairing, discovery_port=0, host="127.0.0.1")
assert server.start(), server.error
print("ready", flush=True)
while True:
    job, box = jobs.get()
    try:
        box["result"] = job()
    except BaseException as exc:
        box["error"] = exc
    box["done"].set()
