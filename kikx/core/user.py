from pathlib import Path

from core.models.kikx import UserDataModel
from core.models.app import AppModel
from core.models.ui import UIConfigModel

from lib.utils import joinpath
from lib.parser import parse_config


class User:
  """Represent User state and behavior. Instance state includes kikx_config."""

  def __init__(self, kikx_config) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      kikx_config (type not declared: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.kikx_config = kikx_config

  @property
  def user_data(self) -> UserDataModel:
    """Implement user data behavior for User.

    Returns:
      UserDataModel."""
    return self.kikx_config.user

  @property
  def storage_path(self) -> Path:
    """Implement storage path behavior for User.

    Returns:
      Path."""
    return self.kikx_config.storage_path

  @property
  def home_path(self) -> Path:
    """Implement home path behavior for User.

    Returns:
      Path."""
    return self.kikx_config.home_path

  @property
  def data_path(self) -> Path:
    """Implement data path behavior for User.

    Returns:
      Path."""
    return self.kikx_config.data_path

  @property
  def apps_path(self) -> Path:
    """Implement apps path behavior for User.

    Returns:
      Path."""
    return self.kikx_config.apps_path

  @property
  def uis_path(self) -> Path:
    """Implement uis path behavior for User.

    Returns:
      Path."""
    return self.kikx_config.uis_path

  @property
  def apps_data_path(self) -> Path:
    """Implement apps data path behavior for User.

    Returns:
      Path."""
    return self.kikx_config.apps_data_path

  # storage/bin path
  def get_path_env(self) -> str:
    """Retrieve or resolve get path env from the current state or supplied inputs.

    Returns:
      str."""
    return str(self.storage_path / "bin")

  # App config in /data/<name>.json
  def get_app_config_file_path(self, app_name: str) -> Path:
    """Retrieve or resolve get app config file path from the current state or supplied inputs.

    Args:
      app_name (str: supplied by the caller).

    Returns:
      Path.

    Raises:
      Exception: When the implementation explicitly raises this error."""
    app_config_path = joinpath(self.apps_data_path, f"{app_name}.json")

    if not app_config_path.is_file():
      raise Exception("App config file not found")

    return app_config_path

  # Save app config
  def save_app_config(
    self, app_name: str, config: AppModel | dict, indent: int = 2
  ) -> None:
    """Apply or persist save app config changes.

    Args:
      app_name (str: supplied by the caller).
      config (AppModel | dict: supplied by the caller).
      indent (int: supplied by the caller).

    Side Effects:
      reads or modifies filesystem data.

    Returns:
      None."""
    obj = config if isinstance(config, AppModel) else AppModel(**config)
    self.get_app_config_file_path(app_name).write_text(
      obj.model_dump_json(indent=indent)
    )

  # Load app config
  def load_app_config(self, app_name: str) -> AppModel:
    """Retrieve or resolve load app config from the current state or supplied inputs.

    Args:
      app_name (str: supplied by the caller).

    Returns:
      AppModel."""
    return parse_config(self.get_app_config_file_path(app_name), AppModel)

  def get_installed_uis(self) -> list[str]:
    """Retrieve or resolve get installed uis from the current state or supplied inputs.

    Returns:
      list[str]."""
    return [p.name for p in self.uis_path.iterdir() if p.is_dir()]

  def is_ui_exists(self, name):
    """Return whether the is ui exists condition is satisfied.

    Args:
      name (type not declared: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return name in self.get_installed_uis()

  # Load ui config
  def load_ui_config(self, ui_name: str) -> UIConfigModel:
    """Retrieve or resolve load ui config from the current state or supplied inputs.

    Args:
      ui_name (str: supplied by the caller).

    Returns:
      UIConfigModel."""
    return parse_config(joinpath(self.uis_path, ui_name, "ui.json"), UIConfigModel)

  # Return installed apps list
  def get_installed_apps(self) -> list[str]:
    """Retrieve or resolve get installed apps from the current state or supplied inputs.

    Returns:
      list[str]."""
    return [p.name for p in self.apps_path.iterdir() if p.is_dir()]

  # if not found raise error
  def check_app_exists(self, app_name: str) -> None:
    """Return whether the check app exists condition is satisfied.

    Args:
      app_name (str: supplied by the caller).

    Returns:
      None.

    Raises:
      Exception: When the implementation explicitly raises this error."""
    if app_name not in self.get_installed_apps():
      raise Exception("App not found")

  async def on_close(self, core) -> None:
    """Implement on close behavior for User. This is an async operation and must be awaited.

    Args:
      core (type not declared: supplied by the caller).

    Returns:
      None."""
    pass
