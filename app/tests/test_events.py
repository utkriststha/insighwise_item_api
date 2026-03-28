"""Tests for the pub/sub event system."""

from unittest.mock import MagicMock
from app.core.events import emitter, EVENT_ITEM_CREATED, EVENT_ITEM_UPDATED, EVENT_ITEM_DELETED


def test_item_created_event_fires():
    handler = MagicMock()
    emitter.on(EVENT_ITEM_CREATED, handler)
    emitter.emit(EVENT_ITEM_CREATED, item_id=1, name="Alice")
    handler.assert_called_once_with(item_id=1, name="Alice")
    emitter.remove_listener(EVENT_ITEM_CREATED, handler)


def test_item_updated_event_fires():
    handler = MagicMock()
    emitter.on(EVENT_ITEM_UPDATED, handler)
    emitter.emit(EVENT_ITEM_UPDATED, item_id=2)
    handler.assert_called_once_with(item_id=2)
    emitter.remove_listener(EVENT_ITEM_UPDATED, handler)


def test_item_deleted_event_fires():
    handler = MagicMock()
    emitter.on(EVENT_ITEM_DELETED, handler)
    emitter.emit(EVENT_ITEM_DELETED, item_id=3)
    handler.assert_called_once_with(item_id=3)
    emitter.remove_listener(EVENT_ITEM_DELETED, handler)
