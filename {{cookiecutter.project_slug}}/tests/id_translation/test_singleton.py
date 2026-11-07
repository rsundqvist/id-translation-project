"""The singleton is created once, under a lock."""

import threading
from concurrent.futures import ThreadPoolExecutor

import pytest

from {{cookiecutter.namespace}}.id_translation import _initialize, config, get_singleton
from {{cookiecutter.namespace}}.id_translation.singleton import _singleton


@pytest.fixture
def fresh(monkeypatch):
    """Start without an instance. The one a test creates is discarded afterwards."""
    monkeypatch.setattr(_singleton, "INSTANCE", None)


def test_recreate_replaces_the_instance(fresh):
    first = get_singleton()
    second = get_singleton(recreate=True)

    assert second is not first
    assert second.online
    assert get_singleton() is second


def test_concurrent_first_calls_create_once(fresh, monkeypatch):
    calls: list[int] = []
    create_translator = _initialize.create_translator

    def counting_create_translator():
        calls.append(threading.get_ident())
        return create_translator()

    monkeypatch.setattr(_initialize, "create_translator", counting_create_translator)

    n_threads = 8
    barrier = threading.Barrier(n_threads)

    def call():
        barrier.wait()  # Reach get_singleton() together, so that the lock is what serializes creation.
        return get_singleton()

    with ThreadPoolExecutor(max_workers=n_threads) as pool:
        futures = [pool.submit(call) for _ in range(n_threads)]
        instances = [future.result() for future in futures]

    assert len(calls) == 1
    assert all(instance is instances[0] for instance in instances)


@pytest.mark.no_database
def test_waiting_for_creation_times_out(fresh, monkeypatch):
    monkeypatch.setattr(config, "SINGLETON_LOCK_TIMEOUT", 0.05)

    with _singleton.LOCK, ThreadPoolExecutor(max_workers=1) as pool:  # A creator that never finishes.
        future = pool.submit(get_singleton)
        with pytest.raises(TimeoutError, match="SINGLETON_LOCK_TIMEOUT"):
            future.result(timeout=5)
