import pytest
from pydantic import ValidationError

from core.models.kikx import KikxConfigModel, ServerModel


def test_server_model_rejects_out_of_range_port():
  """Verify the server port validator rejects ports outside the model range."""
  with pytest.raises(ValidationError):
    ServerModel(port=80)


def test_services_config_deduplicates_disabled_services():
  """Verify duplicate disabled service names are retained only once."""
  config = KikxConfigModel(services={"disabled": ["fs", "fs"]})
  assert config.services.disabled == ["fs"]


def test_empty_auth_access_is_rejected():
  """Verify an empty access key is rejected by the configuration model."""
  with pytest.raises(ValidationError):
    KikxConfigModel(auth={"access": "", "ui": "mui"})
