import os

import pytest

# Tests always run offline on the deterministic stub, even if a key is present locally.
os.environ["BRANDWORLD_MODEL"] = "stub"

from brandworld.knowledge import load_knowledge  # noqa: E402
from brandworld.llm import StubModel  # noqa: E402


@pytest.fixture(scope="session")
def kb():
    return load_knowledge()


@pytest.fixture
def stub():
    return StubModel()


@pytest.fixture(scope="session")
def full_run():
    from brandworld.orchestrator import run_flow

    return run_flow(
        "Slow cleaning routines filmed as calm rituals", auto_approve=True, db_path=":memory:"
    )
