import getpass


def get_username() -> str:
  """Retrieve or resolve get username from the current state or supplied inputs.

  Returns:
    str."""
  return getpass.getuser()
