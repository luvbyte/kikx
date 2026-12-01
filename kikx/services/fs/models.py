from typing import Literal

from pydantic import BaseModel


# ---------------------- File Write
class FileWriteRequest(BaseModel):
  """Represent FileWriteRequest state and behavior. Base classes: BaseModel."""

  filename: str
  content: str
  ensure_dir: bool = False
  mode: Literal["write", "append"] = "write"


# ---------------------- Create Directory
class DirectoryCreateRequest(BaseModel):
  """Represent DirectoryCreateRequest state and behavior. Base classes: BaseModel."""

  dirname: str


# ---------------------- Copy / Move
class CopyMoveRequest(BaseModel):
  """Represent CopyMoveRequest state and behavior. Base classes: BaseModel."""

  source: str | list[str]
  dest: str


# ---------------------- Copy File
class CopyFileRequest(BaseModel):
  """Represent CopyFileRequest state and behavior. Base classes: BaseModel."""

  source: str
  dest: str
  override: bool = False


# ---------------------- Rename
class RenameRequest(BaseModel):
  """Represent RenameRequest state and behavior. Base classes: BaseModel."""

  source: str
  new_name: str


# ---------------------- Delete Paths
class DeleteListModel(BaseModel):
  """Represent DeleteListModel state and behavior. Base classes: BaseModel."""

  paths: list[str]


# ---------------------- Create File
class FileCreateRequest(BaseModel):
  """Represent FileCreateRequest state and behavior. Base classes: BaseModel."""

  filename: str


# ---------------------- Batch
class BatchOperation(BaseModel):
  """Represent BatchOperation state and behavior. Base classes: BaseModel."""

  action: str
  path: str | None = None
  source: str | None = None
  dest: str | None = None
  new_name: str | None = None


# ---------------------- Expose
class ExposeRouteModel(BaseModel):
  """Represent ExposeRouteModel state and behavior. Base classes: BaseModel."""

  path: str
  expires: float | None = None


class BatchExposeRouteModel(BaseModel):
  """Represent BatchExposeRouteModel state and behavior. Base classes: BaseModel."""

  paths: list[ExposeRouteModel | str]
  expires: float | None = None
