import logging
import threading
import typing as t

from .. import config

INSTANCE: t.Optional[config.TRANSLATOR_TYPE] = None
"""The shared instance. Assigned only once initialized, so it may be read without holding ``LOCK``."""

LOCK = threading.Lock()
"""Serializes creation and reset of ``INSTANCE``."""


def get_singleton(*, recreate: bool = False) -> config.TRANSLATOR_TYPE:
    """Get the :class:`~id_translation.Translator` singleton instance.

    The exact type returned depends on :attr:`~{{cookiecutter.namespace}}.id_translation.config.TRANSLATOR_TYPE`. By
    default, this is the regular :class:`id_translation.Translator` type provided by :mod:`id_translation`.

    Thread safe: the instance is created, and its sources initialized, under a lock before it is shared. Creation
    includes source discovery, so call this once during startup rather than from the first request.

    Args:
        recreate: If ``True``, force recreating the current singleton instance.

    Returns:
        A :class:`id_translation.Translator`.

    Raises:
        TimeoutError: If creation by another thread outlasts
            :attr:`~{{cookiecutter.namespace}}.id_translation.config.SINGLETON_LOCK_TIMEOUT`.
    """
    global INSTANCE

    # Read once: another thread's recreate=True may clear the module attribute between a check and a return.
    if not recreate and (instance := INSTANCE) is not None:
        return instance

    timeout = config.SINGLETON_LOCK_TIMEOUT
    if not LOCK.acquire(timeout=timeout):
        raise TimeoutError(f"Singleton not created within SINGLETON_LOCK_TIMEOUT={timeout} seconds.")
    try:
        if recreate and INSTANCE is not None:
            if INSTANCE.online:
                INSTANCE.fetcher.close()
            INSTANCE = None
            logging.getLogger(__package__).info("Singleton reset.")

        if INSTANCE is None:
            INSTANCE = _create()

        return INSTANCE
    finally:
        LOCK.release()


def _create() -> config.TRANSLATOR_TYPE:
    from .._initialize import create_translator

    translator = create_translator()
    assert translator.online, "This should not happen! What did you do?"
    # initialize_sources() resolves the sources and registers fetcher-provided transformers, mutating the instance. It
    # must finish before the instance is assigned to INSTANCE, which the lock-free path in get_singleton() reads.
    translator.initialize_sources()
    return translator
