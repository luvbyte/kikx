from typing import Literal

from pydantic import BaseModel, Field


# ---------------------- Quick Run
class QuickRunModel(BaseModel):
  """Represent QuickRunModel state and behavior. Base classes: BaseModel."""

  cmd: str
  can_sudo: bool = False
  timeout: float | None = None
  input_args: list[str] = Field(default_factory=list)


# ---------------------- Create Task
class CreateTaskModel(BaseModel):
  """Represent CreateTaskModel state and behavior. Base classes: BaseModel."""

  cmd: str
  can_sudo: bool = False
  output_mode: Literal["send", "save", "*"] = "send"


# ---------------------- Task Input
class TaskInputModel(BaseModel):
  """Represent TaskInputModel state and behavior. Base classes: BaseModel."""

  task_id: str
  input_text: str


# ---------------------- Task Command
class TaskCommandModel(BaseModel):
  """Represent TaskCommandModel state and behavior. Base classes: BaseModel."""

  task_id: str
  event: str
  payload: dict
