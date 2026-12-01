from core.auth import Auth
from core.models.kikx import KikxConfigModel
from fastapi import HTTPException


def make_auth(access: str = "test-access") -> Auth:
  """Create an authentication object for isolated tests."""
  config = KikxConfigModel(auth={"access": access, "ui": "mui"})
  return Auth(config)


def test_generate_access_token_accepts_valid_credentials():
  """Verify valid login credentials generate a consumable UI token."""
  auth = make_auth()
  token = auth.generate_access_token("test-access", "mui")
  assert token.endswith("_mui")
  assert auth.check_access_token(token)


def test_generate_access_token_rejects_invalid_credentials():
  """Verify invalid login credentials raise HTTP 401."""
  auth = make_auth()
  try:
    auth.generate_access_token("wrong", "mui")
  except HTTPException as error:
    assert error.status_code == 401
  else:
    raise AssertionError("Invalid credentials must be rejected")


def test_access_token_is_consumed_once():
  """Verify a generated token is accepted once and then consumed."""
  auth = make_auth()
  token = auth.generate_access_token("test-access", "mui")
  assert auth.pop_access_token(token) == token
  assert auth.pop_access_token(token) is None
  assert not auth.check_access_token(token)
