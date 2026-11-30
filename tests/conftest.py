import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bi import generate, model  # noqa: E402


@pytest.fixture(scope="session")
def lines():
    return generate.make_order_lines()


@pytest.fixture(scope="session")
def conn(lines):
    return generate.load_sqlite(lines)


@pytest.fixture(scope="session")
def sales(conn):
    return model.fact_sales(conn)


@pytest.fixture(scope="session")
def status(conn):
    return model.fact_status(conn)


@pytest.fixture(scope="session")
def interco(tmp_path_factory):
    folder = tmp_path_factory.mktemp("excel")
    truth = generate.make_interco_excel(folder)
    return folder, truth
