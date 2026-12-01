from config.setup import PRE_INSTALL_UI
from core.kpm import UIInstaller

from .pkg import fetch_from_github, is_outdated


# ---------------------- UI Actions
async def install_ui(core, url, name, tag):
  """Implement install ui behavior for this module. This is an async operation and must be awaited.

  Args:
    core (type not declared: supplied by the caller).
    url (type not declared: supplied by the caller).
    name (type not declared: supplied by the caller).
    tag (type not declared: supplied by the caller).

  Returns:
    None."""

  def install(extracted_path, source):
    """Implement install behavior for this module.

    Args:
      extracted_path (type not declared: supplied by the caller).
      source (type not declared: supplied by the caller).

    Returns:
      None."""
    UIInstaller(core, name, extracted_path).install(force=True)

  await fetch_from_github(url, name, install, tag=tag)


def get_ui_version(core, name) -> str:
  """Retrieve or resolve get ui version from the current state or supplied inputs.

  Args:
    core (type not declared: supplied by the caller).
    name (type not declared: supplied by the caller).

  Returns:
    str."""
  return core.user.load_ui_config(name).version


# ---------------------- Precheck
async def pre_check_ui(core) -> None:
  """Implement pre check ui behavior for this module. This is an async operation and must be awaited.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    None.

  Raises:
    SystemExit: When the implementation explicitly raises this error."""
  installed = core.user.get_installed_uis()

  for name, (url, tag, required) in PRE_INSTALL_UI.items():
    is_installed = name in installed

    try:
      if is_installed:
        version = get_ui_version(core, name)

        if not is_outdated(version, tag):
          continue

        core.scr.warning(f"UI: {name} outdated. Updating...")
        action = "Updated"
      else:
        core.scr.warning(f"UI: {name} not found. Installing...")
        version = None
        action = "Installed"

      await install_ui(core, url, name, tag)

      if version:
        core.scr.success(f"UI {action}: ({name}) {version} -> {tag}")
      else:
        core.scr.success(f"UI {action}: ({name}) {tag}")

    except Exception as e:
      operation = "Updating" if is_installed else "Installing"
      core.scr.error(f"Error {operation} UI ({name}): {e}")

      if required:
        core.scr.info("Quitting...")
        raise SystemExit from e


# ---------------------- Setup
async def setup_ui(core) -> None:
  """Create or initialize setup ui and return or expose the resulting state. This is an async operation and must be awaited.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    None."""
  await pre_check_ui(core)
