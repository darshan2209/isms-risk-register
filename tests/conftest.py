import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pytest
from isms.db import connect, init_db, seed_sample, seed_controls

@pytest.fixture()
def conn(tmp_path):
    c = connect(tmp_path/"test.db"); init_db(c); yield c; c.close()

@pytest.fixture()
def sample_conn(conn):
    seed_sample(conn); return conn
