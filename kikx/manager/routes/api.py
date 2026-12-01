from fastapi import APIRouter, Depends

from pydantic import BaseModel

from core.models.kikx import KikxConfigModel


from . import get_core


class UpdateSettingsModel(BaseModel):
  """Represent UpdateSettingsModel state and behavior. Base classes: BaseModel."""

  settings: KikxConfigModel


router = APIRouter()


@router.get("/settings")
def get_settings(reset: bool = False, core=Depends(get_core)):
  """Retrieve or resolve get settings from the current state or supplied inputs.

  Args:
    reset (bool: supplied by the caller).
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return core.get_settings(reset=reset)


@router.post("/settings")
def update_settings(payload: UpdateSettingsModel, core=Depends(get_core)):
  """Apply or persist update settings changes.

  Args:
    payload (UpdateSettingsModel: supplied by the caller).
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return core.update_settings(payload.settings)


@router.get("/status")
def status(core=Depends(get_core)):
  """Implement status behavior for this module.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return core.get_status()


@router.get("/kikx/start")
async def kikx_start(core=Depends(get_core)):
  """Implement kikx start behavior for this module. This is an async operation and must be awaited.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return await core.start_kikx_server()


@router.get("/kikx/stop")
async def kikx_stop(core=Depends(get_core)):
  """Implement kikx stop behavior for this module. This is an async operation and must be awaited.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return await core.stop_kikx_server()


@router.get("/kikx/stdout")
def get_kikx_stdout(core=Depends(get_core)):
  """Retrieve or resolve get kikx stdout from the current state or supplied inputs.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return core.get_kikx_stdout()
