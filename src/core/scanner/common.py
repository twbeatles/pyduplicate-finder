from __future__ import annotations

import errno  # noqa: F401  # re-exported via src.core.scanner.common
import fnmatch  # noqa: F401  # re-exported via src.core.scanner.common
import hashlib  # noqa: F401  # re-exported via src.core.scanner.common
import logging
import os
import platform  # noqa: F401  # re-exported via src.core.scanner.common
import threading  # noqa: F401  # re-exported via src.core.scanner.common
import time  # noqa: F401  # re-exported via src.core.scanner.common
from collections import defaultdict  # noqa: F401  # re-exported via src.core.scanner.common
from typing import Any  # noqa: F401  # re-exported via src.core.scanner.common

from PySide6.QtCore import QMutex, QMutexLocker, QThread, Signal  # noqa: F401  # re-exported via src.core.scanner.common

from src.core.cache_manager import CacheManager  # noqa: F401  # re-exported via src.core.scanner.common
from src.utils.i18n import strings  # noqa: F401  # re-exported via src.core.scanner.common

DEBUG_SCAN = os.environ.get("PYDUPLICATEFINDER_DEBUG_SCAN", "").lower() in (
    "1",
    "true",
    "yes",
)
logger = logging.getLogger(__name__)

_ImageHasher = None
try:
    from src.core.image_hash import ImageHasher as _ImageHasher
    from src.core.image_hash import is_available as _image_hash_available
except ImportError:
    _ImageHasher = None

    def _image_hash_available() -> bool:
        return False


IMAGE_HASH_AVAILABLE = bool(_image_hash_available())
_DocumentHasher = None
try:
    from src.core.document_hash import DocumentHasher as _DocumentHasher
    from src.core.document_hash import is_available as _document_hash_available
except ImportError:
    _DocumentHasher = None

    def _document_hash_available() -> bool:
        return False


DOCUMENT_HASH_AVAILABLE = bool(_document_hash_available())
BUFFER_SIZE = 1024 * 1024
