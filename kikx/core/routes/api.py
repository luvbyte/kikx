from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from . import get_core


router = APIRouter()


# ---------------------- Models
class AppsListModel(BaseModel):
  """Represent AppsListModel state and behavior. Base classes: BaseModel."""

  client_id: str = Field(..., description="Client ID")


# ---------------------- Apps
@router.post("/apps/list")
def get_apps_list(data: AppsListModel, core=Depends(get_core)):
  """Retrieve or resolve get apps list from the current state or supplied inputs.

  Args:
    data (AppsListModel: supplied by the caller).
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present.

  Raises:
    HTTPException: When the implementation explicitly raises this error."""
  client = core.clients.get(data.client_id)

  if client is None:
    raise HTTPException(401, "Client not found")

  return sorted(core.get_installed_apps(), key=lambda app: app["title"].lower())


# ---------------------- UI
@router.get("/ui-list")
def get_ui_list(core=Depends(get_core)):
  """Retrieve or resolve get ui list from the current state or supplied inputs.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return {"ui": list(core.user.get_installed_uis()), "default": core.auth.config.ui}
