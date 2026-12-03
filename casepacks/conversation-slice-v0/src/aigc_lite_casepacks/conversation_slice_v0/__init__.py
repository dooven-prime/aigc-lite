"""Offline candidate-state experiment; no host authority or model dependency."""

from .engine import compare_tasks, create_slice, reconnect, verify_slice
from .model import SliceError, cite, identity

__all__ = ["SliceError", "cite", "compare_tasks", "create_slice", "identity", "reconnect", "verify_slice"]
