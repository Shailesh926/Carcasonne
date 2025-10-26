import arcade
import arcade.gui
from dataclasses import dataclass
from typing import Dict, Tuple, Optional, List
import random

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Carcassonne Game"
TILE_SIZE = 60
GRID_SIZE = 20

TILE_DEFINITIONS = {
    # Tile ID: {edges: [N, E, S, W], special: "abbey" or None, flag: bool, count: int}
    0: {'edges': ["C", "R", "G", "R"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'road', 'edges': [1, 3]},
        {'type': 'field', 'points': [2, 7]},
        {'type': 'field', 'points': [4, 5, 6, 3]},
    ]}, # Start Tile
    1: {'edges': ["G", "G", "G", "G"], 'special': "abbey", 'flag': False, 'count': 2, 'features': [
        {'type': 'monastery'},
        {'type': 'field', 'points': [7, 4, 5, 6, 3, 2, 1, 0]},
    ]},
    2: {'edges': ["G", "G", "R", "G"], 'special': "abbey", 'flag': False, 'count': 4, 'features': [
        {'type': 'monastery'},
        {'type': 'road', 'edges': [2]},
        {'type': 'field', 'points': [4, 5, 6, 3, 7, 0, 1, 2]},
    ]},
    3: {'edges': ["C", "C", "C", "C"], 'special': None, 'flag': True, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1, 2, 3]},
    ]},
    4: {'edges': ["C", "C", "G", "C"], 'special': None, 'flag': True, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3]},
         {'type': 'field', 'points': [4, 5]},
    ]},
    5: {'edges': ["C", "C", "G", "C"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3]},
         {'type': 'field', 'points': [4, 5]},
    ]},
    6: {'edges': ["C", "C", "R", "C"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3]},
        {'type': 'field', 'points': [4]},
        {'type': 'field', 'points': [5]},
    ]},
    7: {'edges': ["C", "C", "R", "C"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3]},
        {'type': 'field', 'points': [4]},
        {'type': 'field', 'points': [5]},
    ]},
    8: {'edges': ["C", "C", "G", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [0, 1]},
        {'type': 'field', 'points': [4, 5, 6, 7]},
    ]},
    9: {'edges': ["C", "C", "G", "G"], 'special': None, 'flag': True, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1]},
        {'type': 'field', 'points': [4, 5, 6, 7]},
    ]},
    10: {'edges': ["C", "G", "R", "R"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'road', 'edges': [2, 3]},
        {'type': 'field', 'points': [4, 2, 3, 7]},
        {'type': 'field', 'points': [5, 6]},
    ]},
    11: {'edges': ["C", "C", "R", "R"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0, 1]},
        {'type': 'road', 'edges': [2, 3]},
        {'type': 'field', 'points': [4, 7]},
        {'type': 'field', 'points': [5, 6]},
    ]},
    12: {'edges': ["G", "C", "G", "C"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [1, 3]},
        {'type': 'field', 'points': [0, 1]},
        {'type': 'field', 'points': [5, 4]},
    ]},
    13: {'edges': ["G", "C", "G", "C"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [1, 3]},
        {'type': 'field', 'points': [0 ,1]},
        {'type': 'field', 'points': [5, 4]},
    ]},
    14: {'edges': ["C", "C", "G", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'castle', 'edges': [1]},
        {'type': 'field', 'points': [4, 5, 6, 7]},
    ]},
    15: {'edges': ["C", "G", "C", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'castle', 'edges': [2]},
        {'type': 'field', 'points': [2, 3, 6, 7]},
    ]},
    16: {'edges': ["C", "G", "G", "G"], 'special': None, 'flag': False, 'count': 8, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'field', 'points': [2, 3, 6, 7, 4, 5]},
    ]},
    17: {'edges': ["C", "R", "R", "G"], 'special': None, 'flag': False, 'count': 4, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'road', 'edges': [1, 2]},
        {'type': 'field', 'points': [2, 5, 6, 7]},
        {'type': 'field', 'points': [3, 4]},
    ]},
    18: {'edges': ["C", "G", "R", "R"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'road', 'edges': [2, 3]},
        {'type': 'field', 'points': [2, 3, 4, 7]},
        {'type': 'field', 'points': [5, 6]},
    ]},
    19: {'edges': ["C", "R", "R", "R"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'road', 'edges': [1, 2, 3]},
        {'type': 'field', 'points': [2, 7]},
        {'type': 'field', 'points': [3, 4]},
        {'type': 'field', 'points': [5, 6]},
    ]},
    20: {'edges': ["C", "R", "G", "R"], 'special': None, 'flag': True, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0]},
        {'type': 'road', 'edges': [1, 3]},
        {'type': 'field', 'points': [2, 7]},
        {'type': 'field', 'points': [4, 3, 6, 5]},
    ]},
    21: {'edges': ["R", "G", "R", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'road', 'edges': [0, 2]},
        {'type': 'field', 'points': [1, 3, 2, 4]},
        {'type': 'field', 'points': [0, 5, 6, 7]},
    ]},
    22: {'edges': ["G", "R", "R", "G"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'road', 'edges': [1, 2]},
        {'type': 'field', 'points': [3, 4]},
        {'type': 'field', 'points': [0, 1, 2, 5, 6, 7]},
    ]},
    23: {'edges': ["G", "R", "R", "R"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'road', 'edges': [1, 2, 3]},
        {'type': 'field', 'points': [0, 1, 2, 7]},
        {'type': 'field', 'points': [4, 3]},
        {'type': 'field', 'points': [5, 6]},
    ]},
    24: {'edges': ["R", "R", "R", "R"], 'special': None, 'flag': False, 'count': 9, 'features': [
        {'type': 'road', 'edges': [0, 1, 2, 3]},
        {'type': 'field', 'points': [0, 7]},
        {'type': 'field', 'points': [2, 1]},
        {'type': 'field', 'points': [4, 3]},
        {'type': 'field', 'points': [5, 6]},
    ]},
}

@dataclass
class Tile:
    tile_id: int
    rotation: int  # 0, 90, 180, 270

    def get_texture_index(self):
        """Get the texture index based on tile_id and rotation"""
        # CORRECTED: Uses 0-based tile_id directly
        return self.tile_id * 4 + (self.rotation // 90)
@dataclass
class Meeple:
    player_id: int
    position: Tuple[int, int]
    feature_index: int
    role: str
    
class CarcassonneGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.DARK_OLIVE_GREEN)

        # Game state
        self.board: Dict[Tuple[int, int], Tile] = {}
        self.current_player = 1
        self.scores = {1: 0, 2: 0}
        self.current_tile: Optional[Tile] = None
        self.preview_position: Optional[Tuple[int, int]] = None

        self.tile_deck = []
        self.create_deck()
        self.current_deck_index = 0

        # Textures - you'll need to load your actual images
        self.tile_textures = []

        # Sprite list for rendering tiles
        self.tile_sprite_list = arcade.SpriteList()
        self.preview_sprite = None

        # UI
        self.ui_manager = arcade.gui.UIManager()
        self.ui_manager.enable()

        # Camera for panning
        self.camera_x = 0
        self.camera_y = 0

        # NEW: Track available and placed meeples
        self.meeples_available = {1: 7, 2: 7}
        self.placed_meeples: List[Meeple] = []
        self.meeple_placement_options: List[Dict] = []
        self.last_placed_tile_pos: Optional[Tuple[int, int]] = None
        self.meeple_sprites = arcade.SpriteList()

        # Grid offset (center of screen)
        self.grid_offset_x = SCREEN_WIDTH // 2
        self.grid_offset_y = SCREEN_HEIGHT // 2

        self.setup()

    def create_deck(self):
        """Create and shuffle the tile deck based on definitions."""
        self.tile_deck = []
        for tile_id, data in TILE_DEFINITIONS.items():
            if tile_id==0:
                continue
            else:
                self.tile_deck.extend([tile_id] * data['count'])
        random.shuffle(self.tile_deck)

    def setup(self):
        """Set up the game"""
        self.create_placeholder_textures()

        # Place starting tile at center
        center = (GRID_SIZE // 2, GRID_SIZE // 2)
        # CORRECTED: Use tile_id 0 for the starting tile
        self.board[center] = Tile(tile_id=0, rotation=0)

        # Create sprite for starting tile
        screen_x, screen_y = self.grid_to_screen(center[0], center[1])
        sprite = arcade.Sprite()
        sprite.texture = self.tile_textures[0]
        sprite.center_x = screen_x + TILE_SIZE // 2
        sprite.center_y = screen_y + TILE_SIZE // 2
        sprite.width = TILE_SIZE
        sprite.height = TILE_SIZE
        self.tile_sprite_list.append(sprite)

        # Draw first tile for current player
        self.draw_next_tile()

        # Create UI buttons
        self.setup_ui()

    def create_placeholder_textures(self):
        rotations = [0, 90, 180, 270]
        num_tiles = 25

        for tile_num in range(num_tiles):
            for rot in rotations:
                texture_path = f"tiles/{rot}tile{tile_num}.jpg"
                self.tile_textures.append(arcade.load_texture(texture_path))

    def setup_ui(self):
        """Setup UI elements"""
        v_box = arcade.gui.UIBoxLayout(space_between=10)
        rotate_btn = arcade.gui.UIFlatButton(text="Rotate (R)", width=150)
        rotate_btn.on_click = self.on_rotate_click
        v_box.add(rotate_btn)

        pass_btn = arcade.gui.UIFlatButton(text="Pass Turn", width=150)
        pass_btn.on_click = self.on_pass_click
        v_box.add(pass_btn)

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(
            child=v_box,
            anchor_x="right",
            anchor_y="top",
            align_x=-20,
            align_y=-20
        )
        self.ui_manager.add(anchor)

    def draw_next_tile(self):
        """Draw the next tile from the deck"""
        if self.current_deck_index < len(self.tile_deck):
            tile_id = self.tile_deck[self.current_deck_index]
            self.current_tile = Tile(tile_id=tile_id, rotation=0)
            self.current_deck_index += 1
        else:
            self.current_tile = None
            print("Game Over! No more tiles.")

    def on_rotate_click(self, event):
        """Rotate the current tile"""
        if self.current_tile:
            self.current_tile.rotation = (self.current_tile.rotation + 90) % 360
            # CORRECTED: No need to update texture_index here

    def on_pass_click(self, event):
        """Pass turn to next player"""
        self.switch_player()

    def switch_player(self):
        """Switch to the next player"""
        self.current_player = 2 if self.current_player == 1 else 1
        self.draw_next_tile()

    def grid_to_screen(self, grid_x: int, grid_y: int) -> Tuple[float, float]:
        """Convert grid coordinates to screen coordinates"""
        screen_x = self.grid_offset_x + (grid_x - GRID_SIZE // 2) * TILE_SIZE + self.camera_x
        screen_y = self.grid_offset_y + (grid_y - GRID_SIZE // 2) * TILE_SIZE + self.camera_y
        return screen_x, screen_y

    def screen_to_grid(self, screen_x: float, screen_y: float) -> Tuple[int, int]:
        """Convert screen coordinates to grid coordinates"""
        adjusted_x = screen_x - self.grid_offset_x - self.camera_x
        adjusted_y = screen_y - self.grid_offset_y - self.camera_y
        grid_x = int(adjusted_x // TILE_SIZE + GRID_SIZE // 2)
        grid_y = int(adjusted_y // TILE_SIZE + GRID_SIZE // 2)
        return grid_x, grid_y

    def get_rotated_edges(self, tile: Tile) -> List[str]:
        """Get the edge definition of a tile, adjusted for its rotation."""
        # CORRECTED: Use tile_id directly without subtraction
        edges = TILE_DEFINITIONS[tile.tile_id]['edges']
        rotations = tile.rotation // 90
        return edges[-rotations:] + edges[:-rotations]

    def can_place_tile(self, grid_x: int, grid_y: int, tile: Tile) -> bool:
        if (grid_x, grid_y) in self.board:
            return False

        adjacent_positions = {
            "N": (grid_x, grid_y + 1),
            "E": (grid_x + 1, grid_y),
            "S": (grid_x, grid_y - 1),
            "W": (grid_x - 1, grid_y)
        }

        has_neighbor = False
        current_edges = self.get_rotated_edges(tile)

        for direction, pos in adjacent_positions.items():
            if pos in self.board:
                has_neighbor = True
                neighbor_tile = self.board[pos]
                neighbor_edges = self.get_rotated_edges(neighbor_tile)

                if direction == "N" and current_edges[0] != neighbor_edges[2]: return False
                if direction == "E" and current_edges[1] != neighbor_edges[3]: return False
                if direction == "S" and current_edges[2] != neighbor_edges[0]: return False
                if direction == "W" and current_edges[3] != neighbor_edges[1]: return False

        return has_neighbor

    def place_tile(self, grid_x: int, grid_y: int):
        """Place the current tile on the board"""
        if self.current_tile and self.can_place_tile(grid_x, grid_y, self.current_tile):
            self.board[(grid_x, grid_y)] = Tile(
                tile_id=self.current_tile.tile_id,
                rotation=self.current_tile.rotation
            )

            screen_x, screen_y = self.grid_to_screen(grid_x, grid_y)
            sprite = arcade.Sprite()
            # CORRECTED: Get texture index on-the-fly
            sprite.texture = self.tile_textures[self.current_tile.get_texture_index()]
            sprite.center_x = screen_x + TILE_SIZE // 2
            sprite.center_y = screen_y + TILE_SIZE // 2
            sprite.angle = 0
            sprite.width = TILE_SIZE
            sprite.height = TILE_SIZE
            self.tile_sprite_list.append(sprite)
            
            # TODO: Add scoring logic here
            # self.scores[self.current_player] += 1
            
            self.switch_player()

    def on_draw(self):
        """Render the game"""
        self.clear()

        for x in range(GRID_SIZE + 1):
            screen_x, _ = self.grid_to_screen(x, 0)
            _, screen_y_bottom = self.grid_to_screen(0, 0)
            _, screen_y_top = self.grid_to_screen(0, GRID_SIZE)
            arcade.draw_line(screen_x, screen_y_bottom, screen_x, screen_y_top,
                            arcade.color.GRAY, 1)

        for y in range(GRID_SIZE + 1):
            _, screen_y = self.grid_to_screen(0, y)
            screen_x_left, _ = self.grid_to_screen(0, 0)
            screen_x_right, _ = self.grid_to_screen(GRID_SIZE, 0)
            arcade.draw_line(screen_x_left, screen_y, screen_x_right, screen_y,
                            arcade.color.GRAY, 1)

        self.tile_sprite_list.draw()

        if self.preview_position and self.current_tile:
            grid_x, grid_y = self.preview_position
            # CORRECTED: Pass self.current_tile to the check
            if self.can_place_tile(grid_x, grid_y, self.current_tile):
                screen_x, screen_y = self.grid_to_screen(grid_x, grid_y)
                # CORRECTED: Get texture index on-the-fly
                texture = self.tile_textures[self.current_tile.get_texture_index()]

                center_x = screen_x + TILE_SIZE // 2
                center_y = screen_y + TILE_SIZE // 2

                preview_list = arcade.SpriteList()
                preview_sprite = arcade.Sprite()
                preview_sprite.texture = texture
                preview_sprite.center_x = center_x
                preview_sprite.center_y = center_y
                preview_sprite.angle = 0
                preview_sprite.width = TILE_SIZE
                preview_sprite.height = TILE_SIZE
                preview_sprite.alpha = 128
                preview_list.append(preview_sprite)
                preview_list.draw()

        self.draw_ui_info()
        self.ui_manager.draw()

    def draw_ui_info(self):
        """Draw game information"""
        player_text = f"Current Player: {self.current_player}"
        arcade.draw_text(player_text, 10, SCREEN_HEIGHT - 30,
                        arcade.color.WHITE, 20, bold=True)

        score_text = f"P1: {self.scores[1]}  |  P2: {self.scores[2]}"
        arcade.draw_text(score_text, 10, SCREEN_HEIGHT - 60,
                        arcade.color.WHITE, 16)

        if self.current_tile:
            tile_text = f"Tile: {self.current_tile.tile_id} | Rotation: {self.current_tile.rotation}°"
            arcade.draw_text(tile_text, 10, SCREEN_HEIGHT - 90,
                            arcade.color.YELLOW, 14)

        instructions = "Click to place | R to rotate | Arrow keys to pan"
        arcade.draw_text(instructions, 10, 10, arcade.color.LIGHT_GRAY, 12)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        """Handle mouse motion"""
        grid_x, grid_y = self.screen_to_grid(x, y)
        if 0 <= grid_x < GRID_SIZE and 0 <= grid_y < GRID_SIZE:
            self.preview_position = (grid_x, grid_y)
        else:
            self.preview_position = None

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        """Handle mouse clicks"""
        if button == arcade.MOUSE_BUTTON_LEFT and self.preview_position:
            self.place_tile(self.preview_position[0], self.preview_position[1])

    def on_key_press(self, key: int, modifiers: int):
        """Handle key presses"""
        if key == arcade.key.R:
            self.on_rotate_click(None)
        elif key == arcade.key.LEFT:
            self.camera_x += 20
        elif key == arcade.key.RIGHT:
            self.camera_x -= 20
        elif key == arcade.key.UP:
            self.camera_y -= 20
        elif key == arcade.key.DOWN:
            self.camera_y += 20

def main():
    """Main function"""
    game = CarcassonneGame()
    arcade.run()

if __name__ == "__main__":
    main()