from pydantic import BaseModel


# ---------------------- GitHub Source
class GithubSourceModel(BaseModel):
  """Represent GithubSourceModel state and behavior. Base classes: BaseModel."""

  url: str
  owner: str
  repo: str
  tag: str | None = None
