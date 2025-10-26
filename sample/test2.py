import arcade
import arcade.gui
from dataclasses import dataclass, field
from typing import Dict, Tuple, Optional, List, Set
import random
from collections import deque

# --- Constants ---
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Carcassonne Game"
TILE_SIZE = 80
GRID_SIZE = 50

# --- Data Definitions ---
# (Your verified TILE_DEFINITIONS dictionary)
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
    rotation: int

    def get_texture_index(self):
        return self.tile_id * 4 + (self.rotation // 90)

# NEW: Dataclass to represent a placed meeple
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

        # --- Game State ---
        self.board: Dict[Tuple[int, int], Tile] = {}
        self.current_player = 1
        self.scores = {1: 0, 2: 0}
        self.current_tile: Optional[Tile] = None
        self.preview_position: Optional[Tuple[int, int]] = None
        # NEW: Game state machine to manage turn phases
        self.game_state = "PLACE_TILE"  # Can be PLACE_TILE, PLACE_MEEPLE, GAME_OVER

        # --- Tile Deck ---
        self.tile_deck = []
        self.create_deck()
        self.current_deck_index = 0

        # --- Meeple Management ---
        # NEW: Track available and placed meeples
        self.meeples_available = {1: 7, 2: 7}
        self.placed_meeples: List[Meeple] = []
        self.meeple_placement_options: List[Dict] = []
        self.last_placed_tile_pos: Optional[Tuple[int, int]] = None
        self.meeple_sprites = arcade.SpriteList()

        # --- Graphics & UI ---
        self.tile_textures = []
        self.tile_sprite_list = arcade.SpriteList()
        self.ui_manager = arcade.gui.UIManager()
        self.ui_manager.enable()
        self.camera_x = 0
        self.camera_y = 0
        self.grid_offset_x = SCREEN_WIDTH // 2
        self.grid_offset_y = SCREEN_HEIGHT // 2
        
        self.setup()

    def create_deck(self):
        self.tile_deck = []
        for tile_id, data in TILE_DEFINITIONS.items():
            if tile_id != 0:
                self.tile_deck.extend([tile_id] * data['count'])
        random.shuffle(self.tile_deck)

    def setup(self):
        self.create_placeholder_textures()
        center = (GRID_SIZE // 2, GRID_SIZE // 2)
        self.board[center] = Tile(tile_id=0, rotation=0)
        self.add_tile_sprite(self.board[center], center)
        self.draw_next_tile()
        self.setup_ui()
    
    def add_tile_sprite(self, tile: Tile, grid_pos: Tuple[int, int]):
        screen_x, screen_y = self.grid_to_screen(grid_pos[0], grid_pos[1])

        # Step 1: Create the sprite without any arguments
        sprite = arcade.Sprite()

        # Step 2: Set its properties individually
        sprite.texture = self.tile_textures[tile.get_texture_index()]
        sprite.center_x = screen_x + TILE_SIZE // 2
        sprite.center_y = screen_y + TILE_SIZE // 2
        # Improvement: Calculate scale based on the actual texture being used
        sprite.scale = TILE_SIZE / sprite.texture.width 

        self.tile_sprite_list.append(sprite)

    def create_placeholder_textures(self):
        for tile_num in range(len(TILE_DEFINITIONS)):
            for rot in [0, 90, 180, 270]:
                texture_path = f"tiles/{rot}tile{tile_num}.jpg"
                try:
                    self.tile_textures.append(arcade.load_texture(texture_path))
                except FileNotFoundError:
                    print(f"Warning: Texture not found at {texture_path}")
                    # You might want a real placeholder texture here
                    pass
    
    def setup_ui(self):
        v_box = arcade.gui.UIBoxLayout(space_between=10)
        
        rotate_btn = arcade.gui.UIFlatButton(text="Rotate (R)", width=150)
        rotate_btn.on_click = self.on_rotate_click
        v_box.add(rotate_btn)

        #NEW: Button to skip placing a meeple
        self.pass_meeple_button = arcade.gui.UIFlatButton(text="Confirm Turn", width=150)
        self.pass_meeple_button.on_click = self.on_pass_meeple_click
        self.pass_meeple_button.visible = False # Only visible during meeple placement phase
        v_box.add(self.pass_meeple_button)

        
        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=v_box, anchor_x="right", anchor_y="top", align_x=-20, align_y=-20)
        self.ui_manager.add(anchor)

    def draw_next_tile(self):
        if self.current_deck_index < len(self.tile_deck):
            tile_id = self.tile_deck[self.current_deck_index]
            self.current_tile = Tile(tile_id=tile_id, rotation=0)
            self.current_deck_index += 1
        else:
            self.current_tile = None
            self._handle_end_game()

    def on_rotate_click(self, event):
        if self.game_state == "PLACE_TILE" and self.current_tile:
            self.current_tile.rotation = (self.current_tile.rotation + 90) % 360
    
    # NEW: Handler for the "Confirm Turn" button
    def on_pass_meeple_click(self, event):
        if self.game_state == "PLACE_MEEPLE":
            self.switch_player()

    def switch_player(self):
        # Reset state for the next turn
        self.meeple_placement_options.clear()
        self.pass_meeple_button.visible = False
        self.game_state = "PLACE_TILE"
        
        self.current_player = 2 if self.current_player == 1 else 1
        self.draw_next_tile()

    def grid_to_screen(self, grid_x: int, grid_y: int) -> Tuple[float, float]:
        screen_x = self.grid_offset_x + (grid_x - GRID_SIZE // 2) * TILE_SIZE + self.camera_x
        screen_y = self.grid_offset_y + (grid_y - GRID_SIZE // 2) * TILE_SIZE + self.camera_y
        return screen_x, screen_y

    def screen_to_grid(self, screen_x: float, screen_y: float) -> Tuple[int, int]:
        adjusted_x = screen_x - self.grid_offset_x - self.camera_x
        adjusted_y = screen_y - self.grid_offset_y - self.camera_y
        grid_x = int(round(adjusted_x / TILE_SIZE) + GRID_SIZE // 2)
        grid_y = int(round(adjusted_y / TILE_SIZE) + GRID_SIZE // 2)
        return grid_x, grid_y

    def get_rotated_edges(self, tile: Tile) -> List[str]:
        edges = TILE_DEFINITIONS[tile.tile_id]['edges']
        rotations = tile.rotation // 90
        return edges[-rotations:] + edges[:-rotations]
    
    # --- Core Game Logic ---

    def can_place_tile(self, grid_x: int, grid_y: int, tile: Tile) -> bool:
        if (grid_x, grid_y) in self.board:
            return False
        
        adjacent_positions = {"N": (grid_x, grid_y + 1), "E": (grid_x + 1, grid_y), 
                              "S": (grid_x, grid_y - 1), "W": (grid_x - 1, grid_y)}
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
        if not (self.game_state == "PLACE_TILE" and self.current_tile and self.can_place_tile(grid_x, grid_y, self.current_tile)):
            return

        # Place the tile
        placed_tile = Tile(tile_id=self.current_tile.tile_id, rotation=self.current_tile.rotation)
        self.board[(grid_x, grid_y)] = placed_tile
        self.add_tile_sprite(placed_tile, (grid_x, grid_y))
        self.last_placed_tile_pos = (grid_x, grid_y)

        # Check for completed features and score them
        self._check_for_completed_features(grid_x, grid_y)

        # Transition to meeple placement phase
        self._generate_meeple_placement_options(grid_x, grid_y)
        self.game_state = "PLACE_MEEPLE"
        self.pass_meeple_button.visible = True
    
    # NEW: Meeple placement logic
    def _generate_meeple_placement_options(self, grid_x, grid_y):
        self.meeple_placement_options.clear()
        tile = self.board[(grid_x, grid_y)]
        features = TILE_DEFINITIONS[tile.tile_id]['features']
        
        for i, feature in enumerate(features):
            # Check if this entire feature is already occupied
            is_occupied = False
            # Simple check for now: traverse and find any meeple
            # A full traversal would be needed for a perfect check
            
            if not is_occupied:
                # For simplicity, place markers in the center of the tile
                screen_x, screen_y = self.grid_to_screen(grid_x, grid_y)
                pos_x = screen_x + TILE_SIZE / 2
                pos_y = screen_y + TILE_SIZE / 2
                
                self.meeple_placement_options.append({
                    "pos": (pos_x, pos_y),
                    "feature_index": i,
                    "feature_type": feature['type']
                })

    def place_meeple(self, feature_index: int):
        if not (self.game_state == "PLACE_MEEPLE" and self.meeples_available[self.current_player] > 0):
            return

        pos = self.last_placed_tile_pos
        feature = TILE_DEFINITIONS[self.board[pos].tile_id]['features'][feature_index]
        
        # Determine role based on feature type
        role_map = {"castle": "knight", "road": "robber", "monastery": "monk", "field": "farmer"}
        role = role_map.get(feature['type'])

        if role:
            meeple = Meeple(self.current_player, pos, feature_index, role)
            self.placed_meeples.append(meeple)
            self.meeples_available[self.current_player] -= 1
            
            # Add a visual sprite for the meeple
            color = arcade.color.BLUE_SAPPHIRE if self.current_player == 1 else arcade.color.ROSE_RED
            screen_x, screen_y = self.grid_to_screen(pos[0], pos[1])
            # Offset slightly to see tile underneath
            meeple_sprite = arcade.SpriteCircle(TILE_SIZE // 6, color)
            meeple_sprite.center_x = screen_x + TILE_SIZE / 2 + random.randint(-5, 5)
            meeple_sprite.center_y = screen_y + TILE_SIZE / 2 + random.randint(-5, 5)
            meeple_sprite.properties['meeple_ref'] = meeple
            self.meeple_sprites.append(meeple_sprite)

        self.switch_player()

    # NEW: Scoring engine placeholder
    def _check_for_completed_features(self, grid_x, grid_y):
        # This is a placeholder for the complex traversal logic.
        # A full implementation would check all features connected to the new tile.
        
        # Check for completed monastery
        self._check_monastery_completion((grid_x, grid_y))
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                if dx == 0 and dy == 0: continue
                neighbor_pos = (grid_x + dx, grid_y + dy)
                self._check_monastery_completion(neighbor_pos)
    
    def _check_monastery_completion(self, pos):
        if pos not in self.board: return
        tile = self.board[pos]
        features = TILE_DEFINITIONS[tile.tile_id]['features']
        for i, feature in enumerate(features):
            if feature['type'] == 'monastery':
                # Check 8 neighbors
                is_complete = True
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        if (pos[0] + dx, pos[1] + dy) not in self.board:
                            is_complete = False
                            break
                    if not is_complete: break
                
                if is_complete:
                    meeples_on_feature = [m for m in self.placed_meeples if m.position == pos and m.feature_index == i]
                    if meeples_on_feature:
                        for meeple in meeples_on_feature:
                            self.scores[meeple.player_id] += 9
                            self._return_meeple(meeple)

    def _return_meeple(self, meeple_to_return: Meeple):
        self.meeples_available[meeple_to_return.player_id] += 1
        if meeple_to_return in self.placed_meeples:
            self.placed_meeples.remove(meeple_to_return)
        
        # Remove the corresponding sprite
        for sprite in self.meeple_sprites:
            if sprite.properties.get('meeple_ref') == meeple_to_return:
                sprite.remove_from_sprite_lists()
                break
    
    # NEW: End-game logic
    def _handle_end_game(self):
        self.game_state = "GAME_OVER"
        print("--- FINAL SCORING ---")
        
        # Score incomplete features (simplified: 1 point per tile/meeple)
        for meeple in list(self.placed_meeples):
            if meeple.role != 'farmer':
                self.scores[meeple.player_id] += 1 # Simplified scoring
                print(f"Player {meeple.player_id} gets 1 point for incomplete {meeple.role}.")

        # Score fields (farmers)
        self._score_fields()

    def _score_fields(self):
        # This requires a full graph traversal of the entire board to identify fields
        # and check adjacency to completed cities. This is a highly complex task.
        # Placeholder for field scoring:
        print("Field scoring is complex and not fully implemented.")
        # For each farmer, give 1 point as a placeholder
        for meeple in self.placed_meeples:
            if meeple.role == 'farmer':
                 self.scores[meeple.player_id] += 1
                 print(f"Player {meeple.player_id} gets 1 placeholder point for a farmer.")


    # --- Drawing and Input Handling ---

    def on_draw(self):
        self.clear()
        self.tile_sprite_list.draw()
        self.meeple_sprites.draw() # NEW: Draw meeples

        if self.preview_position and self.current_tile and self.game_state == "PLACE_TILE":
            grid_x, grid_y = self.preview_position
            if self.can_place_tile(grid_x, grid_y, self.current_tile):
                screen_x, screen_y = self.grid_to_screen(grid_x, grid_y)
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

        # NEW: Draw meeple placement options
        if self.game_state == "PLACE_MEEPLE":
            for option in self.meeple_placement_options:
                arcade.draw_circle_filled(option['pos'][0], option['pos'][1], TILE_SIZE / 5, arcade.color.YELLOW_ORANGE)

        self.draw_ui_info()
        self.ui_manager.draw()
        
        if self.game_state == "GAME_OVER":
            arcade.draw_rectangle_filled(self.width/2, self.height/2, 400, 200, arcade.color.BLACK_OLIVE)
            arcade.draw_text("GAME OVER", self.width/2, self.height/2 + 40, arcade.color.WHITE, 40, anchor_x="center")
            final_scores = f"P1: {self.scores[1]} | P2: {self.scores[2]}"
            arcade.draw_text(final_scores, self.width/2, self.height/2 - 20, arcade.color.WHITE, 24, anchor_x="center")


    def draw_ui_info(self):
        player_text = f"Player: {self.current_player} (Meeples: {self.meeples_available[self.current_player]})"
        arcade.draw_text(player_text, 10, self.height - 30, arcade.color.WHITE, 20, bold=True)
        score_text = f"P1: {self.scores[1]}  |  P2: {self.scores[2]}"
        arcade.draw_text(score_text, 10, self.height - 60, arcade.color.WHITE, 16)
        if self.current_tile:
            tile_text = f"Tile: {self.current_tile.tile_id} | Rot: {self.current_tile.rotation}°"
            arcade.draw_text(tile_text, 10, self.height - 90, arcade.color.YELLOW, 14)

    def on_mouse_motion(self, x: float, y: float, dx: float, dy: float):
        if self.game_state == "PLACE_TILE":
            grid_x, grid_y = self.screen_to_grid(x, y)
            self.preview_position = (grid_x, grid_y)

    def on_mouse_press(self, x: float, y: float, button: int, modifiers: int):
        if button == arcade.MOUSE_BUTTON_LEFT:
            if self.game_state == "PLACE_TILE" and self.preview_position:
                self.place_tile(self.preview_position[0], self.preview_position[1])
            elif self.game_state == "PLACE_MEEPLE":
                for option in self.meeple_placement_options:
                    dist_sq = (option['pos'][0] - x)**2 + (option['pos'][1] - y)**2
                    if dist_sq < (TILE_SIZE / 5)**2:
                        self.place_meeple(option['feature_index'])
                        break
    
    def on_key_press(self, key: int, modifiers: int):
        if key == arcade.key.R:
            self.on_rotate_click(None)

def main():
    game = CarcassonneGame()
    arcade.run()

if __name__ == "__main__":
    main()