from pathlib import Path

from core.models.kikx import KikxConfigModel


# ---------------------- Setup FS
class SetupFS:
  """Represent SetupFS state and behavior. Instance state includes _pre_create_paths, fs_path."""

  def __init__(self, path: str | Path):
    """Initialize the instance and configure its runtime state.

    Args:
      path (str | Path: supplied by the caller).

    Side Effects:
      reads or modifies filesystem data.

    Returns:
      None."""
    self.fs_path = Path(path)
    self.fs_path.mkdir(parents=True, exist_ok=True)

    self._pre_create_paths = [
      "apps",
      "bin",
      "config",
      "data/app",
      "data/data",
      "etc",
      "home",
      "temp",
      "ui",
      "logs",
      "share",
      "home/share/images/bg",
    ]

  def ensure_dir(self, path, parents=True, exist_ok=True) -> Path:
    """Create or initialize ensure dir and return or expose the resulting state.

    Args:
      path (type not declared: supplied by the caller).
      parents (type not declared: supplied by the caller).
      exist_ok (type not declared: supplied by the caller).

    Side Effects:
      reads or modifies filesystem data.

    Returns:
      Path."""
    path = self.fs_path / path
    path.mkdir(parents=parents, exist_ok=exist_ok)
    return path

  def ensure_dirs(self, *paths) -> None:
    """Create or initialize ensure dirs and return or expose the resulting state.

    Args:
      paths (type not declared: additional positional arguments).

    Returns:
      None."""
    for path in paths:
      self.ensure_dir(path)

  def pre_create(self):
    """Create or initialize pre create and return or expose the resulting state.

    Returns:
      None."""
    self.ensure_dirs(*self._pre_create_paths)

  def create_config(self, path: Path, data) -> None:
    """Create or initialize create config and return or expose the resulting state.

    Args:
      path (Path: supplied by the caller).
      data (type not declared: supplied by the caller).

    Side Effects:
      reads or modifies filesystem data.

    Returns:
      None."""
    path.write_text(data.model_dump_json(indent=2), encoding="utf-8")

  def setup_config(self, config):
    """Create or initialize setup config and return or expose the resulting state.

    Args:
      config (type not declared: supplied by the caller).

    Returns:
      None."""
    config = KikxConfigModel(**config)
    self.create_config(self.fs_path / "config/kikx.json", config)
