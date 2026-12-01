from core.models.ui import UIConfigModel


class ClientUI:
  """Represent ClientUI state and behavior. Instance state includes config, name."""

  def __init__(self, name: str, config: UIConfigModel) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      name (str: supplied by the caller).
      config (UIConfigModel: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.name: str = name
    self.config: UIConfigModel = config
