import json

from core.setup.fs import SetupFS


def test_setup_fs_pre_create_creates_expected_directories(tmp_path):
  """Verify setup creates the standard storage directory structure."""
  setup = SetupFS(tmp_path)
  setup.pre_create()
  assert (tmp_path / "apps").is_dir()
  assert (tmp_path / "config").is_dir()
  assert (tmp_path / "home/share/images/bg").is_dir()
  assert (tmp_path / "logs").is_dir()


def test_setup_fs_writes_valid_kikx_config(tmp_path):
  """Verify setup writes a validated KIKX configuration JSON file."""
  setup = SetupFS(tmp_path)
  setup.pre_create()
  setup.setup_config(
    {"auth": {"access": "test-access", "ui": "mui"}, "user": {"name": "test-user"}}
  )
  config_path = tmp_path / "config/kikx.json"
  assert config_path.is_file()
  with config_path.open(encoding="utf-8") as config_file:
    config = json.load(config_file)
  assert config["auth"]["access"] == "test-access"
  assert config["user"]["name"] == "test-user"
