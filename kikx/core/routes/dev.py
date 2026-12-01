from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse

from core.utils import kikx_core_info_dump


router = APIRouter()


# ---------------------- Core
def get_core(request: Request):
  """Retrieve or resolve get core from the current state or supplied inputs.

  Args:
    request (Request: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return request.app.state.core


# ---------------------- Auth
@router.get("/lazy-login", tags=["Auth"])
def lazy_login(key: str, ui: str, core=Depends(get_core)):
  """Implement lazy login behavior for this module.

  Args:
    key (str: supplied by the caller).
    ui (str: supplied by the caller).
    core (type not declared: supplied by the caller).

  Side Effects:
    touches authentication, credential, or privilege-sensitive state.

  Returns:
    A value produced by the implementation; no explicit return annotation is present.

  Raises:
    HTTPException: When the implementation explicitly raises this error."""
  if not core.user.is_ui_exists(ui):
    raise HTTPException(404, "UI not found")

  access_token = core.auth.generate_access_token(key, ui)

  response = RedirectResponse("/")
  response.set_cookie(
    key="access_token", value=access_token, httponly=True, samesite="strict"
  )

  return response


@router.get("/generate", tags=["Auth"])
def generate(key: str, ui: str, core=Depends(get_core)):
  """Implement generate behavior for this module.

  Args:
    key (str: supplied by the caller).
    ui (str: supplied by the caller).
    core (type not declared: supplied by the caller).

  Side Effects:
    touches authentication, credential, or privilege-sensitive state.

  Returns:
    A value produced by the implementation; no explicit return annotation is present.

  Raises:
    HTTPException: When the implementation explicitly raises this error."""
  if not core.user.is_ui_exists(ui):
    raise HTTPException(404, "UI not found")

  access_token = core.auth.generate_access_token(key, ui)

  return {"access_token": access_token}


# ---------------------- Core Info
@router.get("/core-info-dump")
def dump_core_info(core=Depends(get_core)):
  """Implement dump core info behavior for this module.

  Args:
    core (type not declared: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  return kikx_core_info_dump(core)


# ---------------------- Web
@router.get("/{path:path}")
def serve(path: str):
  """Implement serve behavior for this module.

  Args:
    path (str: supplied by the caller).

  Returns:
    A value produced by the implementation; no explicit return annotation is present."""
  if not path.strip():
    path = "index.html"

  return FileResponse(Path("web", "dev", path))
