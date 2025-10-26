# game_objects.py
from dataclasses import dataclass
from typing import Tuple

@dataclass
class Tile:
    """Represents a tile with its ID and rotation."""
    tile_id: int
    rotation: int

    def get_texture_index(self) -> int:
        """Calculates the index for the texture list based on ID and rotation."""
        return self.tile_id * 4 + (self.rotation // 90)
    
@dataclass(frozen=True)
class Meeple:
    """Represents a placed meeple on the board."""
    player_id: int
    position: Tuple[int, int]
    feature_index: int
    role: str


def rotate_point(x: float, y: float, rotation: int) -> Tuple[float, float]:
    """Rotates a point (x, y) clockwise around (0, 0)."""
    if rotation == 0:
        return (x, y)
    elif rotation == 90:
        return (y, -x)
    elif rotation == 180:
        return (-x, -y)
    elif rotation == 270:
        return (-y, x)
    return (x, y) # Default case