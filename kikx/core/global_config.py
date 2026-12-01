class KikxGConfig:
  """Represent KikxGConfig state and behavior. Instance state includes dev_mode."""

  def __init__(self) -> None:
    """Initialize the instance and configure its runtime state.

    Returns:
      None; initializes instance state."""
    self.dev_mode: bool = True


# ---------------------- Global Config
class GlobalConfig:
  """Represent GlobalConfig state and behavior."""

  _instance = None
  kikx = KikxGConfig()

  def __new__(cls):
    """Implement Python special-method behavior for new.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    if cls._instance is None:
      cls._instance = super().__new__(cls)
      cls._instance.kikx = KikxGConfig()

    return cls._instance
