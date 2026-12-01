from pathlib import Path

from lib.utils import ensure_dir, joinpath


class Storage:
  """Represent Storage state and behavior. Instance state includes storage_path."""

  def __init__(self, storage_path: str | Path) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      storage_path (str | Path: supplied by the caller).

    Returns:
      None; initializes instance state.

    Raises:
      Exception: When the implementation explicitly raises this error."""
    self.storage_path: Path = Path(storage_path)

    if not self.storage_path.exists():
      raise Exception("Storage path not found")

    if not self.storage_path.is_dir():
      raise Exception("Storage path must be a directory")

    # Pre-create important subdirectories if not exists
    precreate = [
      "home",
      "apps",
      "share",
      "data",
      "data/app",
      "data/data",
      "bin",
      "root",
      "etc",
      "logs",
    ]

    for name in precreate:
      ensure_dir(self.storage_path / name)

  @property
  def path(self) -> Path:
    """Implement path behavior for Storage.

    Returns:
      Path."""
    return self.storage_path

  def info(self) -> dict:
    """Implement info behavior for Storage.

    Returns:
      dict."""
    return {"path": str(self.path)}

  def join(self, *parts: str | Path) -> Path:
    """Implement join behavior for Storage.

    Args:
      parts (str | Path: additional positional arguments).

    Returns:
      Path."""
    return joinpath(self.storage_path, *parts)
