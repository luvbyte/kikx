from typing import Any


# remove forever
class KVStorage:
  """Represent KVStorage state and behavior. Instance state includes __storage."""

  def __init__(self) -> None:
    """Initialize the instance and configure its runtime state.

    Returns:
      None; initializes instance state."""
    self.__storage: dict[str, Any] = {}

  def get(self, key: str, fallback: Any | None = None) -> Any | None:
    """Implement get behavior for KVStorage.

    Args:
      key (str: supplied by the caller).
      fallback (Any | None: supplied by the caller).

    Returns:
      Any | None."""
    return self.__storage.get(key, fallback)

  def set(self, key: str, value: Any) -> None:
    """Implement set behavior for KVStorage.

    Args:
      key (str: supplied by the caller).
      value (Any: supplied by the caller).

    Returns:
      None."""
    self.__storage[key] = value

  def has(self, key: str) -> bool:
    """Implement has behavior for KVStorage.

    Args:
      key (str: supplied by the caller).

    Returns:
      bool."""
    return key in self.__storage

  def get_or_set(self, key: str, value: Any) -> Any:
    """Retrieve or resolve get or set from the current state or supplied inputs.

    Args:
      key (str: supplied by the caller).
      value (Any: supplied by the caller).

    Returns:
      Any."""
    if not self.has(key):
      self.set(key, value)

    return self.get(key)

  def pop(self, key: str, raise_error: bool = True) -> Any | None:
    """Implement pop behavior for KVStorage.

    Args:
      key (str: supplied by the caller).
      raise_error (bool: supplied by the caller).

    Returns:
      Any | None."""
    return self.__storage.pop(key) if raise_error else self.__storage.pop(key, None)

  def reset(self) -> None:
    """Implement reset behavior for KVStorage.

    Returns:
      None."""
    self.__storage = {}
