from typing import Any, Literal

from pydantic import BaseModel, Field


# ---------------------- Types
EXTRATYPES = str | int | float | bool | list[str]


# ---------------------- Alert
class AlertModel(BaseModel):
  """Represent AlertModel state and behavior. Base classes: BaseModel."""

  message: str

  uid: str | None = None
  type: Literal["info", "warning", "success", "error"] = "info"
  label: str | None = None
  extra: dict[str, EXTRATYPES] = Field(default_factory=dict)
  priority: Literal["less", "high", "normal"] = "normal"
  sticky: bool = False
  silent: bool = False


# ---------------------- User Settings
class UserSettingsModel(BaseModel):
  """Represent UserSettingsModel state and behavior. Base classes: BaseModel."""

  settings: dict


# ---------------------- Client App Event
class ClientAppEventModel(BaseModel):
  """Represent ClientAppEventModel state and behavior. Base classes: BaseModel."""

  app_id: str
  event: str
  payload: Any


# ---------------------- Invoke
class InvokeModel(BaseModel):
  """Represent InvokeModel state and behavior. Base classes: BaseModel."""

  action: str
  payload: dict[str, Any]
  res_id: str | None = None
