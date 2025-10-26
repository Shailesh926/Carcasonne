# main.py
import arcade
import arcade.gui
import random
from typing import Tuple, Optional, List

# Import from our new files
from game_model import GameModel
from game_objects import Tile, Meeple, rotate_point
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE, TILE_SIZE, TILE_DEFINITIONS, GRID_SIZE
)

class CarcassonneGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.DARK_OLIVE_GREEN)

        # The View owns the Model
        self.model = GameModel()

        # --- Graphics & UI ---
        self.tile_textures: List[arcade.Texture] = []
        self.tile_sprite_list = arcade.SpriteList()
        self.meeple_sprites = arcade.SpriteList()
        self.ui_manager = arcade.gui.UIManager()
        self.ui_manager.enable()
        self.pass_meeple_button: Optional[arcade.gui.UIFlatButton] = None

        # --- Camera & Coords ---
        self.camera_x = 0
        self.camera_y = 0
        self.grid_offset_x = SCREEN_WIDTH // 2
        self.grid_offset_y = SCREEN_HEIGHT // 2
        # Stores the grid coord the mouse is hovering over
        self.preview_position: Optional[Tuple[int, int]] = None

        self.setup()

    def setup(self):
        """Sets up the View based on the Model's initial state."""
        self.create_placeholder_textures()
        
        # Read the initial board state from the model
        for grid_pos, tile in self.model.board.items():
            self.add_tile_sprite(tile, grid_pos)
            
        self.setup_ui()

    def add_tile_sprite(self, tile: Tile, grid_pos: Tuple[int, int]):
        """Creates an Arcade sprite for a given Tile object."""
        screen_x, screen_y = self.grid_to_screen(grid_pos[0], grid_pos[1])
        sprite = arcade.Sprite()
        try:
            sprite.texture = self.tile_textures[tile.get_texture_index()]
            sprite.center_x = screen_x + TILE_SIZE // 2
            sprite.center_y = screen_y + TILE_SIZE // 2
            sprite.scale = TILE_SIZE / sprite.texture.width
            self.tile_sprite_list.append(sprite)
        except IndexError:
            print(f"Error: Texture index {tile.get_texture_index()} out of range.")
        
    def add_meeple_sprite(self, meeple: Meeple):
        """Creates an Arcade sprite for a given Meeple object AT THE
           CORRECT FEATURE POSITION."""
        color = arcade.color.BLUE_SAPPHIRE if meeple.player_id == 1 else arcade.color.ROSE_RED
        
        # Get the tile's base screen position
        screen_x, screen_y = self.grid_to_screen(meeple.position[0], meeple.position[1])
        base_x = screen_x + TILE_SIZE / 2
        base_y = screen_y + TILE_SIZE / 2

        # Get the tile to find its rotation
        tile = self.model.board[meeple.position]
        
        # Get the feature's unrotated marker_pos
        try:
            feature = TILE_DEFINITIONS[tile.tile_id]['features'][meeple.feature_index]
            marker_x, marker_y = feature['marker_pos']
        except (KeyError, IndexError):
            marker_x, marker_y = 0, 0 # Default to center

        # Rotate the marker_pos
        (rot_x, rot_y) = rotate_point(marker_x, marker_y, tile.rotation)

        # Create the sprite
        meeple_sprite = arcade.SpriteCircle(TILE_SIZE // 10, color)
        
        # Set its final position
        meeple_sprite.center_x = base_x + rot_x
        meeple_sprite.center_y = base_y + rot_y
        
        # Store a reference to the model's meeple object
        meeple_sprite.properties['meeple_ref'] = meeple 
        self.meeple_sprites.append(meeple_sprite)

    def remove_meeple_sprite(self, meeple_to_return: Meeple):
        """Finds and removes the sprite corresponding to a meeple object."""
        for sprite in self.meeple_sprites:
            if sprite.properties.get('meeple_ref') == meeple_to_return:
                sprite.remove_from_sprite_lists()
                break

    def create_placeholder_textures(self):
        """Loads all tile textures into memory."""
        for tile_num in range(len(TILE_DEFINITIONS)):
            for rot in [0, 90, 180, 270]:
                texture_path = f"tiles/{rot}tile{tile_num}.jpg"
                try:
                    self.tile_textures.append(arcade.load_texture(texture_path))
                except FileNotFoundError:
                    print(f"Warning: Texture not found at {texture_path}")
                    # Create a dummy texture
                    img = arcade.create_image(TILE_SIZE, TILE_SIZE, (255, 0, 255, 128))
                    self.tile_textures.append(arcade.Texture(img))
    
    def setup_ui(self):
        """Initializes the UI buttons."""
        v_box = arcade.gui.UIBoxLayout(space_between=10)
        
        rotate_btn = arcade.gui.UIFlatButton(text="Rotate (R)", width=150)
        rotate_btn.on_click = self.on_rotate_click
        v_box.add(rotate_btn)

        self.pass_meeple_button = arcade.gui.UIFlatButton(text="Confirm Turn", width=150)
        self.pass_meeple_button.on_click = self.on_pass_meeple_click
        self.pass_meeple_button.visible = False # Only visible during meeple placement
        v_box.add(self.pass_meeple_button)

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=v_box, anchor_x="right", anchor_y="top", align_x=-20, align_y=-20)
        self.ui_manager.add(anchor)

    # --- Coordinate Conversion (View Responsibility) ---

    def grid_to_screen(self, grid_x: int, grid_y: int) -> Tuple[float, float]:
        """Converts board grid coordinates to screen pixel coordinates."""
        screen_x = self.grid_offset_x + (grid_x - GRID_SIZE // 2) * TILE_SIZE + self.camera_x
        screen_y = self.grid_offset_y + (grid_y - GRID_SIZE // 2) * TILE_SIZE + self.camera_y
        return screen_x, screen_y

    def screen_to_grid(self, screen_x: float, screen_y: float) -> Tuple[int, int]:
        """Converts screen pixel coordinates to board grid coordinates."""
        adjusted_x = screen_x - self.grid_offset_x - self.camera_x
        adjusted_y = screen_y - self.grid_offset_y - self.camera_y
        grid_x = int(round(adjusted_x / TILE_SIZE) + GRID_SIZE // 2)
        grid_y = int(round(adjusted_y / TILE_SIZE) + GRID_SIZE // 2)
        return grid_x, grid_y

    # --- Controller Methods (Input Handling) ---

    def on_rotate_click(self, event):
        """Controller: Tell the model to rotate its tile."""
        self.model.rotate_current_tile()
    
    def on_pass_meeple_click(self, event):
        """Controller: Tell the model to skip meeple placement."""
        if self.model.game_state == "PLACE_MEEPLE":
            self.model.complete_turn()

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        """Controller: Update the View's preview position."""
        if self.model.game_state == "PLACE_TILE":
            grid_x, grid_y = self.screen_to_grid(x, y)
            self.preview_position = (grid_x, grid_y)

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        """Controller: Translate click into a game action."""
        if button != arcade.MOUSE_BUTTON_LEFT:
            return

        if self.model.game_state == "PLACE_TILE" and self.preview_position:
            # (This part is unchanged)
            result = self.model.try_place_tile(self.preview_position[0], self.preview_position[1])
            if result:
                placed_tile, returned_meeples = result
                self.add_tile_sprite(placed_tile, self.preview_position)
                for meeple in returned_meeples:
                    self.remove_meeple_sprite(meeple)

        elif self.model.game_state == "PLACE_MEEPLE":
            # --- This logic is now updated ---
            if self.model.last_placed_tile_pos:
                # Get the base screen position of the tile
                screen_x, screen_y = self.grid_to_screen(self.model.last_placed_tile_pos[0], self.model.last_placed_tile_pos[1])
                base_x = screen_x + TILE_SIZE / 2
                base_y = screen_y + TILE_SIZE / 2
                
                # Check if click hit a meeple option
                for option in self.model.meeple_placement_options:
                    # Calculate the option's final screen position
                    offset_x, offset_y = option['pos_offset']
                    option_x = base_x + offset_x
                    option_y = base_y + offset_y
                    
                    # Check distance
                    dist_sq = (option_x - x)**2 + (option_y - y)**2
                    if dist_sq < (TILE_SIZE / 10)**2: # Using your old click radius
                        # --- Tell the model to act ---
                        new_meeple = self.model.try_place_meeple(option['feature_index'])
                        
                        if new_meeple:
                            self.add_meeple_sprite(new_meeple)
                        break # Stop checking after one click

    def on_key_press(self, key: int, modifiers: int):
        """Controller: Translate key press to game action."""
        if key == arcade.key.R:
            self.model.rotate_current_tile()

    # --- View Method (Drawing) ---

    def on_draw(self):
        """Renders the game state from the model to the screen."""
        self.clear()
        
        # 1. Draw sprites
        self.tile_sprite_list.draw()
        self.meeple_sprites.draw()

        # 2. Draw tile preview (reading from model)
        if self.preview_position and self.model.current_tile and self.model.game_state == "PLACE_TILE":
            # Ask the model if this spot is valid
            if self.model.can_place_tile(self.preview_position[0], self.preview_position[1], self.model.current_tile):
                screen_x, screen_y = self.grid_to_screen(self.preview_position[0], self.preview_position[1])
                try:
                    texture = self.tile_textures[self.model.current_tile.get_texture_index()]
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
                except IndexError:
                    pass # Error already printed in setup

        if self.model.game_state == "PLACE_MEEPLE":
            if self.pass_meeple_button: self.pass_meeple_button.visible = True
            
            if self.model.last_placed_tile_pos:
                # Get the base screen position of the tile
                screen_x, screen_y = self.grid_to_screen(self.model.last_placed_tile_pos[0], self.model.last_placed_tile_pos[1])
                base_x = screen_x + TILE_SIZE / 2
                base_y = screen_y + TILE_SIZE / 2

                # Draw a circle for each *specific* option
                for option in self.model.meeple_placement_options:
                    offset_x, offset_y = option['pos_offset']
                    arcade.draw_circle_filled(base_x + offset_x, 
                                              base_y + offset_y, 
                                              TILE_SIZE / 10, 
                                              arcade.color.YELLOW_ORANGE)
        else:
            if self.pass_meeple_button: self.pass_meeple_button.visible = False

        # 4. Draw UI
        self.draw_ui_info()
        self.ui_manager.draw()
        
        # 5. Draw Game Over (reading from model)
        if self.model.game_state == "GAME_OVER":
            arcade.draw_rectangle_filled(self.width/2, self.height/2, 400, 200, arcade.color.BLACK_OLIVE)
            arcade.draw_text("GAME OVER", self.width/2, self.height/2 + 40, arcade.color.WHITE, 40, anchor_x="center")
            final_scores = f"P1: {self.model.scores[1]} | P2: {self.model.scores[2]}"
            arcade.draw_text(final_scores, self.width/2, self.height/2 - 20, arcade.color.WHITE, 24, anchor_x="center")

    def draw_ui_info(self):
        """Draws UI text by reading directly from the model."""
        player_text = f"Player: {self.model.current_player} (Meeples: {self.model.meeples_available[self.model.current_player]})"
        arcade.draw_text(player_text, 10, self.height - 30, arcade.color.WHITE, 20, bold=True)
        
        score_text = f"P1: {self.model.scores[1]}  |  P2: {self.model.scores[2]}"
        arcade.draw_text(score_text, 10, self.height - 60, arcade.color.WHITE, 16)
        
        if self.model.current_tile:
            tile_text = f"Tile: {self.model.current_tile.tile_id} | Rot: {self.model.current_tile.rotation}°"
            arcade.draw_text(tile_text, 10, self.height - 90, arcade.color.YELLOW, 14)

def main():
    """Main function to start the game."""
    game = CarcassonneGame()
    arcade.run()

if __name__ == "__main__":
    main()