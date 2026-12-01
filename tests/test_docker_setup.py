import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace


PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = PROJECT_ROOT / "kikx"
if str(APP_ROOT) not in sys.path:
  sys.path.insert(0, str(APP_ROOT))


def load_module(name: str, path: Path):
  """Retrieve or resolve load module from the current state or supplied inputs.

  Args:
    name (str: supplied by the caller).
    path (Path: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  spec = importlib.util.spec_from_file_location(name, path)
  assert spec is not None and spec.loader is not None
  module = importlib.util.module_from_spec(spec)
  sys.modules[name] = module
  spec.loader.exec_module(module)
  return module


def test_volumes_environment_value_is_a_path(tmp_path, monkeypatch):
  """Verify volumes environment value is a path behavior with an isolated pytest case.

  Args:
    tmp_path (type not declared: supplied by the caller).
    monkeypatch (type not declared: supplied by the caller).

  Returns:
    None."""
  with monkeypatch.context() as env:
    env.setenv("KIKX_VOLUMES", str(tmp_path / "volumes"))
    config_setup = load_module(
      "config_setup_env_test", APP_ROOT / "config" / "setup.py"
    )
    assert config_setup.VOLUMES_PATH == tmp_path / "volumes"


def test_ask_storage_path_stays_inside_volumes(tmp_path, monkeypatch):
  """Verify ask storage path stays inside volumes behavior with an isolated pytest case.

  Args:
    tmp_path (type not declared: supplied by the caller).
    monkeypatch (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  outside = tmp_path.parent / "outside"
  (tmp_path / "escape").symlink_to(tmp_path.parent, target_is_directory=True)

  class Prompt:
    """Represent Prompt state and behavior."""

    answers = ["../outside", str(outside), ".", "escape/child", "safe-storage"]
    error_count = 0

    def ask(self, *_args):
      """Implement ask behavior for Prompt.

      Args:
        _args (type not declared: additional positional arguments).

      Returns:
        A value produced by the implementation; no explicit return annotation is present."""
      return self.answers.pop(0)

    def error(self, _message):
      """Implement error behavior for Prompt.

      Args:
        _message (type not declared: supplied by the caller).

      Returns:
        None."""
      self.error_count += 1

  prompt = Prompt()
  setup_module = load_module("kikx_setup_test", APP_ROOT / "setup.py")
  monkeypatch.setattr(setup_module, "VOLUMES_PATH", tmp_path)
  monkeypatch.setattr(setup_module, "scr", prompt)

  assert setup_module.ask_storage_path() == tmp_path / "safe-storage"
  assert prompt.error_count == 4


def test_docker_initialization_preserves_existing_config(tmp_path, monkeypatch):
  """Verify docker initialization preserves existing config behavior with an isolated pytest case.

  Args:
    tmp_path (type not declared: supplied by the caller).
    monkeypatch (type not declared: supplied by the caller).

  Side Effects:
    reads or modifies filesystem data; touches authentication, credential, or privilege-sensitive state.

  Returns:
    None."""
  entrypoint_path = PROJECT_ROOT / "docker-entrypoint.py"
  entrypoint = load_module("docker_entrypoint_test", entrypoint_path)

  monkeypatch.setattr(entrypoint, "VOLUMES_PATH", tmp_path)
  monkeypatch.setattr(entrypoint, "STORAGE_NAME", "storage")
  monkeypatch.setenv("KIKX_ACCESS_KEY", "first-key")
  monkeypatch.setenv("KIKX_USERNAME", "test-user")
  monkeypatch.setattr(
    entrypoint.pwd, "getpwnam", lambda _name: SimpleNamespace(pw_uid=65534)
  )
  monkeypatch.setattr(
    entrypoint.grp, "getgrnam", lambda _name: SimpleNamespace(gr_gid=65534)
  )
  monkeypatch.setattr(entrypoint.os, "chown", lambda *_args: None)

  entrypoint.initialize_storage()
  config_path = tmp_path / "storage" / "config" / "kikx.json"
  initial_config = config_path.read_text(encoding="utf-8")

  monkeypatch.setenv("KIKX_ACCESS_KEY", "replacement-key")
  entrypoint.initialize_storage()

  assert config_path.read_text(encoding="utf-8") == initial_config
  assert '"access": "first-key"' in initial_config
