import hashlib
from pathlib import Path


# Hash file
def hash_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
  """Implement hash file behavior for this module.

  Args:
    path (Path: supplied by the caller).
    chunk_size (int: supplied by the caller).

  Side Effects:
    reads or modifies filesystem data.

  Returns:
    str."""
  hasher = hashlib.sha256()

  with path.open("rb") as f:
    while chunk := f.read(chunk_size):
      hasher.update(chunk)

  return hasher.hexdigest()
