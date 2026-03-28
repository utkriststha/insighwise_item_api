"""
Centralised logging setup.
Call configure_logging() once at startup; every module then does:
    import logging
    logger = logging.getLogger(__name__)
This gives us per-module log names (e.g. "app.services.item") and
a single place to adjust format / level.
"""
import logging
import sys

# TODO: Add structured logging for the API. - JSON logging.
# TODO: Local file logging for dev/local env

def setup_logging(level: int = logging.INFO) -> None:
    fmt = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    logging.basicConfig(
        level=level,
        format=fmt,
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    # Quieten noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
