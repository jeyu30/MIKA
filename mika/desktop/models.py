"""Data models for screen observations and bounded pointer targets."""
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class ScreenPoint:
    x: int
    y: int

    def validate(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Screen dimensions must be positive.")
        if not (0 <= self.x < width and 0 <= self.y < height):
            raise ValueError("Pointer target is outside the screen bounds.")

@dataclass(frozen=True, slots=True)
class ScreenFrame:
    width: int
    height: int
    captured_at: str
    image_bytes: bytes

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Screen dimensions must be positive.")
        if not self.image_bytes:
            raise ValueError("Screen frame must contain image bytes.")

@dataclass(frozen=True, slots=True)
class UIElement:
    label: str
    role: str
    bounds: tuple[int, int, int, int]

    def __post_init__(self) -> None:
        if not self.label.strip() or not self.role.strip():
            raise ValueError("UI element label and role must not be empty.")
        x, y, width, height = self.bounds
        if x < 0 or y < 0 or width <= 0 or height <= 0:
            raise ValueError("UI element bounds are invalid.")
