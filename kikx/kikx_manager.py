from manager.main import manager


def main():
  """Implement main behavior for this module.

  Returns:
    None."""
  import uvicorn

  uvicorn.run(manager, port=8012)


if __name__ == "__main__":
  main()
