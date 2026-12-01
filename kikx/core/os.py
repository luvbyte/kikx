import os
import platform
import shutil

from pathlib import Path

from lib.os import get_username


class OS:
  """Represent OS state and behavior. Instance state includes architecture, machine, name, processor, release, system, version."""

  def __init__(self):
    """Initialize the instance and configure its runtime state.

    Returns:
      None; initializes instance state."""
    self.name = os.name
    self.system = platform.system()
    self.release = platform.release()
    self.version = platform.version()
    self.machine = platform.machine()
    self.processor = platform.processor()
    self.architecture = platform.architecture()[0]

  # ---------------------- System information

  @property
  def info(self) -> dict:
    """Implement info behavior for OS.

    Returns:
      dict."""
    return {
      "name": self.name,
      "system": self.system,
      "release": self.release,
      "version": self.version,
      "machine": self.machine,
      "processor": self.processor,
      "architecture": self.architecture,
    }

  @property
  def is_windows(self):
    """Return whether the is windows condition is satisfied.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return self.system == "Windows"

  @property
  def is_linux(self):
    """Return whether the is linux condition is satisfied.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return self.system == "Linux"

  @property
  def is_macos(self):
    """Return whether the is macos condition is satisfied.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return self.system == "Darwin"

  @property
  def cpu_count(self):
    """Implement cpu count behavior for OS.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return os.cpu_count()

  @property
  def username(self):
    """Implement username behavior for OS.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return get_username()

  @property
  def home(self):
    """Implement home behavior for OS.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return Path.home()

  @property
  def cwd(self):
    """Implement cwd behavior for OS.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return Path.cwd()

  # ---------------------- Environment variables

  def getenv(self, key, default=None):
    """Implement getenv behavior for OS.

    Args:
      key (type not declared: supplied by the caller).
      default (type not declared: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return os.getenv(key, default)

  def setenv(self, key, value):
    """Implement setenv behavior for OS.

    Args:
      key (type not declared: supplied by the caller).
      value (type not declared: supplied by the caller).

    Returns:
      None."""
    os.environ[key] = str(value)

  def unsetenv(self, key):
    """Implement unsetenv behavior for OS.

    Args:
      key (type not declared: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return os.environ.pop(key, None)

  @property
  def environment(self):
    """Implement environment behavior for OS.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return dict(os.environ)

  # ---------------------- Commands

  def which(self, program):
    """Implement which behavior for OS.

    Args:
      program (type not declared: supplied by the caller).

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return shutil.which(program)

  def __repr__(self):
    """Implement Python special-method behavior for repr.

    Returns:
      A value produced by the implementation; no explicit return annotation is present."""
    return (
      f"OS(system={self.system!r}, "
      f"release={self.release!r}, "
      f"architecture={self.architecture!r})"
    )
