import json

from pathlib import Path
from typing import IO, Any, Optional, Type, Union, Generic, TypeVar

from pydantic import BaseModel, ValidationError


T = TypeVar("T", bound=BaseModel)


def load_or_create_config(path: Path, model: Type[T]) -> T:
  """Retrieve or resolve load or create config from the current state or supplied inputs.

  Args:
    path (Path: supplied by the caller).
    model (Type[T]: supplied by the caller).

  Side Effects:
    reads or modifies filesystem data.

  Returns:
    T."""
  try:
    data = json.loads(path.read_text(encoding="utf-8"))
    return model.model_validate(data)
  except (FileNotFoundError, json.JSONDecodeError, ValueError, TypeError):
    config = model()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(config.model_dump_json(indent=2), encoding="utf-8")
    return config


def parse_file(file: IO, model: Optional[Type[BaseModel]] = None) -> Any:
  """Transform or normalize parse file data.

  Args:
    file (IO: supplied by the caller).
    model (Optional[Type[BaseModel]]: supplied by the caller).

  Returns:
    Any.

  Raises:
    ValueError: When the implementation explicitly raises this error."""
  try:
    data = json.load(file)
  except Exception as e:
    raise ValueError("Failed to parse file") from e

  if model is None:
    return data

  try:
    return model.model_validate(data)
  except ValidationError as e:
    raise ValueError(f"Invalid structure for model {model.__name__}") from e


def parse_config(
  file_path: Union[str, Path], model: Optional[Type[BaseModel]] = None
) -> Any:
  """Transform or normalize parse config data.

  Args:
    file_path (Union[str, Path]: supplied by the caller).
    model (Optional[Type[BaseModel]]: supplied by the caller).

  Side Effects:
    reads or modifies filesystem data.

  Returns:
    Any.

  Raises:
    FileNotFoundError: When the implementation explicitly raises this error.
    RuntimeError: When the implementation explicitly raises this error.
    ValueError: When the implementation explicitly raises this error."""
  file_path = Path(file_path)

  try:
    with open(file_path, "r") as file:
      return parse_file(file, model)

  except FileNotFoundError as e:
    raise FileNotFoundError(f"Config file not found: {file_path}") from e

  except json.JSONDecodeError as e:
    raise ValueError(f"Invalid Json format in {file_path}") from e

  except Exception as e:
    raise RuntimeError(f"Unexpected error parsing {file_path}") from e


class ParseConfig(Generic[T]):
  """Represent ParseConfig state and behavior. Base classes: Generic[T]. Instance state includes _data, model, path."""

  def __init__(self, path: Path, model: type[T], lorc=False) -> None:
    """Initialize the instance and configure its runtime state.

    Args:
      path (Path: supplied by the caller).
      model (type[T]: supplied by the caller).
      lorc (type not declared: supplied by the caller).

    Returns:
      None; initializes instance state."""
    self.path = path
    self.model = model

    try:
      self.load()
    except Exception:
      if not lorc:
        raise
      self.set_default_config()

  @property
  def data(self) -> T:
    """Implement data behavior for ParseConfig.

    Returns:
      T."""
    return self._data

  @property
  def data_obj(self) -> dict:
    """Implement data obj behavior for ParseConfig.

    Returns:
      dict."""
    return self.data.model_dump()

  def set_default_config(self):
    """Apply or persist set default config changes.

    Returns:
      None."""
    self._data = self.model()
    self.save()

  def load(self) -> T:
    """Implement load behavior for ParseConfig.

    Returns:
      T."""
    self._data = parse_config(self.path, self.model)
    return self._data

  def save(self) -> None:
    """Implement save behavior for ParseConfig.

    Side Effects:
      reads or modifies filesystem data.

    Returns:
      None."""
    self.path.write_text(self.data.model_dump_json(indent=2), encoding="utf-8")
