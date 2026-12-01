from fastapi import Request


def get_core(request: Request):
  """Retrieve or resolve get core from the current state or supplied inputs.

  Args:
          request (Request: supplied by the caller).

  Returns:
          A value produced by the implementation; no explicit return annotation is present."""
  return request.app.state.core
