"""Launch the MIKA Windows desktop application."""
from mika.core.config import load_settings
from mika.gui.app import run

def main() -> None:
    run(load_settings())

if __name__ == "__main__":
    main()
