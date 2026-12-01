from pydantic import BaseModel, ConfigDict


class StrictBaseModel(BaseModel):
  """Represent StrictBaseModel state and behavior. Base classes: BaseModel."""

  model_config = ConfigDict(extra="forbid")
