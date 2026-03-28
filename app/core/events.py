"""
Pub/Sub event system using pyee (EventEmitter).
Decouples side-effects (logging, notifications, future webhooks) from core business logic.
"""

import logging
from pyee import EventEmitter

logger = logging.getLogger(__name__)

# Single global emitter - acts as the event bus for the whole app
emitter = EventEmitter()

# --- Event name constants (avoids magic strings scattered across codebase) ---
EVENT_ITEM_CREATED = "item.created"
EVENT_ITEM_UPDATED = "item.updated"
EVENT_ITEM_DELETED = "item.deleted"


# --- Event Handlers ---
# These run synchronously in the same thread when emit() is called.

@emitter.on(EVENT_ITEM_CREATED)
def on_item_created(item_id: int, name: str):
    logger.info("[EVENT] Item created | id=%s name=%s", item_id, name)
    # TODO: Send welcome email, trigger analytics, notify webhooks, etc.


@emitter.on(EVENT_ITEM_UPDATED)
def on_item_updated(item_id: int):
    logger.info("[EVENT] Item updated | id=%s", item_id)
    # TODO: Invalidate cache, push real-time update to WebSocket clients, etc.


@emitter.on(EVENT_ITEM_DELETED)
def on_item_deleted(item_id: int):
    logger.info("[EVENT] Item deleted | id=%s", item_id)
    # TODO: Cleanup related resources, archive record, etc.
