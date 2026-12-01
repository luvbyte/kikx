from typing import Any

from fastapi import HTTPException

from core.models.kikx import AuthModel

from lib.utils import generate_uuid


# ---------------------- Auth
class Auth:
  """Represent Auth state and behavior. Instance state includes access_tokens, kikx_config."""

  def __init__(self, kikx_config) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      kikx_config (type not declared: supplied by the caller).

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      None; initializes instance state."""
    self.kikx_config = kikx_config
    self.access_tokens: list[str] = []

  @property
  def config(self) -> AuthModel:
    """Implement config behavior for Auth.

    Returns:
      AuthModel."""
    return self.kikx_config.auth

  def info(self) -> dict[str, Any]:
    """Implement info behavior for Auth.

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      dict[str, Any]."""
    return {"tokens": self.access_tokens}

  def pop_access_token(self, access_token: str) -> str | None:
    """Remove, close, or stop pop access token and update lifecycle state.

    Args:
      access_token (str: supplied by the caller).

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      str | None."""
    try:
      self.access_tokens.remove(access_token)
      return access_token
    except ValueError:
      return None

  def generate_access_token(self, access_key: str, ui: str) -> str:
    """Implement generate access token behavior for Auth.

    Args:
      access_key (str: supplied by the caller).
      ui (str: supplied by the caller).

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      str.

    Raises:
      HTTPException: When the implementation explicitly raises this error."""
    if access_key != self.config.access:
      raise HTTPException(status_code=401, detail="Invalid credentials")

    uid = f"{generate_uuid()}_{ui}"
    self.access_tokens.append(uid)

    return uid

  def check_access_token(self, token: str) -> bool:
    """Return whether the check access token condition is satisfied.

    Args:
      token (str: supplied by the caller).

    Side Effects:
      touches authentication, credential, or privilege-sensitive state.

    Returns:
      bool."""
    return token in self.access_tokens
