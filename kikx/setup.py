# Setup kikx fs
import shutil

from pathlib import Path

from core.console import Console
from core.setup.fs import SetupFS
from core.__about__ import __version__

from config.setup import VOLUMES_PATH, KIKX_CONFIG


scr = Console()


# ---------------------- Config


def ask_option():
  """Implement ask option behavior for this module.

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  scr.warning("Storage path already exists...")

  while True:
    option = scr.ask("Select [ (C)ontinue/(O)verride/(Q)uit ] ").strip().lower()

    if option in {"c", "o", "q"}:
      return option

    scr.error("Invalid option. Please select (c/o/q).")


def ask_storage_path():
  """Implement ask storage path behavior for this module.

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  volumes_path = Path(VOLUMES_PATH).expanduser().resolve()

  while True:
    fs_name = scr.ask("Enter storage name", "kikxfs").strip()

    storage_name = Path(fs_name)
    if not fs_name or storage_name.is_absolute() or ".." in storage_name.parts:
      scr.error("Enter a storage name inside the volumes directory.")
      continue

    path = (volumes_path / storage_name).resolve()

    # Resolve first so symlinks and traversal cannot redirect setup outside volumes.
    if path == volumes_path or not path.is_relative_to(volumes_path):
      scr.error("Storage path must be inside the volumes directory.")
      continue

    return path


def remove_existing_path(fs_path):
  """Remove, close, or stop remove existing path and update lifecycle state.

  Args:
    fs_path (type not declared: supplied by the caller).

  Side Effects:
    reads or modifies filesystem data.

  Returns:
    None."""
  if fs_path.is_dir() and not fs_path.is_symlink():
    shutil.rmtree(fs_path)
  else:
    fs_path.unlink()


# ---------------------- Main


def main():
  """Implement main behavior for this module.

  Returns:
    None."""
  scr.print_banner()
  scr.title(f"KIKX SETUP v{__version__}")

  fs_path = ask_storage_path()

  if fs_path.exists():
    option = ask_option()

    if option == "q":
      scr.print("Setup cancelled.")
      return

    if option == "o":
      try:
        remove_existing_path(fs_path)
      except OSError as e:
        scr.error(f"Unable to remove storage path: {e}")
        return

  try:
    setup = SetupFS(fs_path)
    setup.pre_create()
  except OSError as e:
    scr.error(f"Unable to initialize storage: {e}")
    return

  access_key = scr.ask("Set access key", "kikx").strip()
  username = scr.ask("Set username", "kikx").strip()
  setup.setup_config(
    {**KIKX_CONFIG, "auth": {"access": access_key}, "user": {"name": username}}
  )

  scr.title("SETUP COMPLETE")


if __name__ == "__main__":
  try:
    main()
  except KeyboardInterrupt:
    scr.print("\nSetup cancelled.")
  except Exception as e:
    scr.error(e)
