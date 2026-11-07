"""Configuration constants."""

import typing as _t
from pathlib import Path as _Path
from uuid import UUID as _UUID

from id_translation import Translator as _Translator

# from id_translation import types as _tt

# from {{cookiecutter.namespace}}.id_translation import customization as _customization


IdType = int | str | _UUID
"""The kind of IDs we wish to translate."""
NameType: _t.TypeAlias = str
"""Type of names we wish to translate, such as a pandas.Dataframe column name."""
SourceType: _t.TypeAlias = NameType
"""Name types for sources, such as SQL table names."""

# TRANSLATOR_TYPE = _customization.CustomTranslator  # Uncomment to use custom implementation
TRANSLATOR_TYPE = _Translator[NameType, SourceType, IdType]
"""The Translator implementation to use."""

_config_root = _Path(__file__).parent.joinpath("config/")

MAIN_CONFIGURATION_PATH = _config_root.joinpath("main.toml")
"""Contains all configuration which is not specific to a single fetcher."""
FETCHING_CONFIGURATION_PATHS = sorted(_config_root.glob("fetching/*.toml"))
"""Contains configuration for sources, typically databases.

Sorted so that fetcher order -- and hence the ``load_cached_translator()`` cache fingerprint -- does not
depend on the order the filesystem returns the files in.
"""

BASE_CACHE_DIR = _Path.home().joinpath(".{{cookiecutter.namespace}}/id-translation/")
"""Root location for cached data and persistent instances.

Default location is ``~/.{{cookiecutter.namespace}}/id-translation/``.
"""

TRANSLATOR_CACHE_DIR = BASE_CACHE_DIR / "translator"
"""Location where the persistent ``Translator`` instance is stored.

.. seealso:

   :func:`{{cookiecutter.namespace}}.id_translation.load_cached_translator`.
"""

SINGLETON_LOCK_TIMEOUT = 60.0
"""Seconds to wait for another thread to finish creating the singleton before raising ``TimeoutError``.

Creation includes source discovery, which may be slow against a large or distant database. Raise this if startup
legitimately takes longer. See :func:`~{{cookiecutter.namespace}}.id_translation.singleton.get_singleton`.
"""
