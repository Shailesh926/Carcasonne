# game_model.py
import random
from typing import Dict, Tuple, Optional, List, Set, Any
from collections import deque
from game_objects import Tile, Meeple, rotate_point
from constants import TILE_DEFINITIONS, GRID_SIZE, OPPOSITE_EDGE, ADJACENT_POS, FIELD_POINT_ADJACENT_EDGE, FIELD_POINT_CONNECTIONS, FIELD_POINTS_ON_EDGE



class GameModel:
    """
    Manages the entire game state and logic (The "Model" in MVC).
    It knows nothing about drawing, pixels, or Arcade.
    """
    def __init__(self):
        # --- Game State ---
        self.board: Dict[Tuple[int, int], Tile] = {}
        self.current_player = 1
        self.scores = {1: 0, 2: 0}
        self.current_tile: Optional[Tile] = None
        self.game_state = "PLACE_TILE"  # PLACE_TILE, PLACE_MEEPLE, GAME_OVER

        # --- Tile Deck ---
        self.tile_deck: List[int] = []
        self.create_deck()
        self.current_deck_index = 0

        # --- Meeple Management ---
        self.meeples_available = {1: 7, 2: 7}
        self.placed_meeples: List[Meeple] = []
        self.meeple_placement_options: List[Dict[str, Any]] = []
        self.last_placed_tile_pos: Optional[Tuple[int, int]] = None

        self.processed_city_segments: Set[Tuple[int, int, int]] = set()
        
        self.setup_initial_board()

    def setup_initial_board(self):
        """Sets up the starting tile on the board."""
        center = (GRID_SIZE // 2, GRID_SIZE // 2)
        self.board[center] = Tile(tile_id=0, rotation=0)
        self.prepare_next_tile()

    def create_deck(self):
        """Populates and shuffles the tile deck based on definitions."""
        self.tile_deck = []
        for tile_id, data in TILE_DEFINITIONS.items():
            if tile_id != 0:
                self.tile_deck.extend([tile_id] * data['count'])
        random.shuffle(self.tile_deck)

    def prepare_next_tile(self):
        """Gets the next tile from the deck and sets it as current_tile."""
        if self.current_deck_index < len(self.tile_deck):
            tile_id = self.tile_deck[self.current_deck_index]
            self.current_tile = Tile(tile_id=tile_id, rotation=0)
            self.current_deck_index += 1
        else:
            self.current_tile = None
            self._handle_end_game()

    def rotate_current_tile(self):
        """Rotates the tile being held by the player."""
        if self.game_state == "PLACE_TILE" and self.current_tile:
            self.current_tile.rotation = (self.current_tile.rotation + 90) % 360

    def get_rotated_edges(self, tile: Tile) -> List[str]:
        """Gets the edge types [N, E, S, W] for a tile, considering its rotation."""
        edges = TILE_DEFINITIONS[tile.tile_id]['edges']
        rotations = tile.rotation // 90
        return edges[-rotations:] + edges[:-rotations]
    
    def can_place_tile(self, grid_x: int, grid_y: int, tile: Tile) -> bool:
        """Checks if placing 'tile' at (grid_x, grid_y) is a valid move."""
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

    def try_place_tile(self, grid_x: int, grid_y: int) -> Optional[Tuple[Tile, List[Meeple]]]:
        """
        Attempts to place the current tile.
        If successful, updates board, scores, and returns the
        placed tile and any meeples that were returned from scoring.
        """
        if not (self.game_state == "PLACE_TILE" and self.current_tile and self.can_place_tile(grid_x, grid_y, self.current_tile)):
            return None

        placed_tile = Tile(tile_id=self.current_tile.tile_id, rotation=self.current_tile.rotation)
        self.board[(grid_x, grid_y)] = placed_tile
        self.last_placed_tile_pos = (grid_x, grid_y)

        returned_meeples = self._check_for_completed_features(grid_x, grid_y)

        self._generate_meeple_placement_options(grid_x, grid_y)
        self.game_state = "PLACE_MEEPLE"
        
        return placed_tile, returned_meeples
    
    def _is_feature_occupied(self, pos: Tuple[int, int], feature_index: int) -> bool:
        """
        Checks if a feature is already occupied by any meeple by
        traversing the entire connected feature.
        """
        feature = TILE_DEFINITIONS[self.board[pos].tile_id]['features'][feature_index]
        feature_type = feature['type']

        if feature_type == 'monastery':
            # Monasteries are self-contained. You can always place a monk.
            return False

        if feature_type == 'road' or feature_type == 'castle':
            visited_segments: Set[Tuple[int, int, int]] = set()
            # We re-use _traverse_feature, which returns (is_complete, score, meeples_list)
            _, _, meeples = self._traverse_feature(
                pos, feature_index, feature_type, visited_segments
            )
            # If the list of meeples is not empty, it's occupied.
            return len(meeples) > 0

        if feature_type == 'field':
            # We re-use _traverse_field. It needs a "dummy" farmer
            # to start the traversal from the new, empty segment.
            dummy_farmer = Meeple(player_id=0, position=pos, feature_index=feature_index, role='farmer')
            
            # This cache is only used by the callee, so an empty one is fine.
            visited_farmers_cache: Set[Meeple] = set() 
            
            # _traverse_field returns (farmers_list, num_cities)
            farmers_found, _ = self._traverse_field(dummy_farmer, visited_farmers_cache)
            
            # If the traversal found any *real* farmers (not our dummy),
            # the list will not be empty, and the feature is occupied.
            print(farmers_found)
            return len(farmers_found) > 0
        
        return False # Should not be reached

    def try_place_meeple(self, feature_index: int) -> Optional[Meeple]:
        """
        Attempts to place a meeple on the last placed tile.
        If successful, returns the new Meeple object for the View.
        """
        if not (self.game_state == "PLACE_MEEPLE" and self.meeples_available[self.current_player] > 0):
            return None

        pos = self.last_placed_tile_pos
        if not pos: return None

        tile = self.board[pos]
        feature = TILE_DEFINITIONS[tile.tile_id]['features'][feature_index]
        
        
        is_occupied = self._is_feature_occupied(pos, feature_index)
        if is_occupied:
            return None

        role_map = {"castle": "knight", "road": "robber", "monastery": "monk", "field": "farmer"}
        role = role_map.get(feature['type'])

        if role:
            meeple = Meeple(self.current_player, pos, feature_index, role)
            self.placed_meeples.append(meeple)
            self.meeples_available[self.current_player] -= 1
            
            self.complete_turn()
            return meeple

        self.complete_turn()
        return None

    def complete_turn(self):
        """Finalizes the turn (or skips meeple) and prepares for the next player."""
        self.meeple_placement_options.clear()
        self.game_state = "PLACE_TILE"
        self.current_player = 2 if self.current_player == 1 else 1
        self.prepare_next_tile()

    def _generate_meeple_placement_options(self, grid_x, grid_y):
        """
        Generates a list of valid meeple placements on the new tile,
        including their specific rotated screen coordinates.
        """
        self.meeple_placement_options.clear()
        pos = (grid_x, grid_y)
        tile = self.board[pos]
        features = TILE_DEFINITIONS[tile.tile_id]['features']
        
        for i, feature in enumerate(features):
            is_occupied = self._is_feature_occupied(pos, i)
            
            if not is_occupied:
                # 1. Get the unrotated marker_pos from our new data
                try:
                    marker_x, marker_y = feature['marker_pos']
                except KeyError:
                    print(f"Warning: 'marker_pos' not defined for tile {tile.tile_id}, feature {i}")
                    marker_x, marker_y = 0, 0 # Default to center
                
                # 2. Rotate it based on the tile's rotation
                (rot_x, rot_y) = rotate_point(marker_x, marker_y, tile.rotation)
                
                # 3. Store all the info the View will need
                self.meeple_placement_options.append({
                    "feature_index": i,
                    "feature_type": feature['type'],
                    "pos_offset": (rot_x, rot_y) # The rotated offset
                })
    def _check_for_completed_features(self, grid_x, grid_y) -> List[Meeple]:
        """
        Checks all features connected to the new tile (and its neighbors)
        for completion. Scores them and returns a list of meeples to be returned.
        """
        all_returned_meeples: List[Meeple] = []
        
        features_processed_this_turn: Set[Tuple[int, int, int]] = set()

        positions_to_check = [(grid_x + dx, grid_y + dy) for dx in range(-1, 2) for dy in range(-1, 2)]

        for pos in positions_to_check:
            if pos not in self.board:
                continue

            tile = self.board[pos]
            tile_id = tile.tile_id
            features = TILE_DEFINITIONS[tile_id]['features']

            for i, feature in enumerate(features):
                feature_key = (pos[0], pos[1], i)
                if feature_key in features_processed_this_turn:
                    continue

                feature_type = feature['type']

                if feature_type == 'road' or feature_type == 'castle':
                    visited_in_bfs: Set[Tuple[int, int, int]] = set()
                    is_complete, score, meeples = self._traverse_feature(
                        pos, i, feature_type, visited_in_bfs
                    )
                    
                    features_processed_this_turn.update(visited_in_bfs)

                    if is_complete and meeples:
                        self.distribute_score(meeples, score)
                        for meeple in meeples:
                            self._return_meeple(meeple)
                            all_returned_meeples.append(meeple)
                
                elif feature_type == 'monastery':
                    returned = self._check_monastery_completion(pos)
                    if returned:
                        features_processed_this_turn.add(feature_key)
                        all_returned_meeples.extend(returned)

        return all_returned_meeples
    
    def _check_monastery_completion(self, pos: Tuple[int, int]) -> List[Meeple]:
        """Checks if a monastery at 'pos' is complete. Returns meeples to be removed."""
        if pos not in self.board: 
            return []
            
        tile = self.board[pos]
        features = TILE_DEFINITIONS[tile.tile_id]['features']
        meeples_to_return: List[Meeple] = []
        
        for i, feature in enumerate(features):
            if feature['type'] == 'monastery':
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
                            meeples_to_return.append(meeple)
                            
        for meeple in meeples_to_return:
            self._return_meeple(meeple)
            
        return meeples_to_return

    def _return_meeple(self, meeple_to_return: Meeple):
        """Internal model logic to return a meeple to a player's supply."""
        self.meeples_available[meeple_to_return.player_id] += 1
        if meeple_to_return in self.placed_meeples:
            self.placed_meeples.remove(meeple_to_return)
    
    def distribute_score(self, meeples: List[Meeple], score: int):
        """Distributes score to the player(s) with the most meeples on a feature."""
        if not meeples:
            return

        player_meeple_count = {1: 0, 2: 0}
        for meeple in meeples:
            if meeple in self.placed_meeples:
                player_meeple_count[meeple.player_id] += 1
        
        max_meeples = max(player_meeple_count.values())
        
        if max_meeples == 0:
            return

        for player_id, count in player_meeple_count.items():
            if count == max_meeples:
                print(f"Player {player_id} gets {score} points for a completed feature.")
                self.scores[player_id] += score

    def _traverse_feature(self, start_pos: Tuple[int, int], start_feature_index: int, 
                          feature_type: str, visited: Set[Tuple[int, int, int]]) -> \
                          Tuple[bool, int, List[Meeple]]:
        """
        Traverses a connected feature (road/castle) using BFS.
        'visited' is an output parameter, populated by this function.

        Returns:
            - bool: is_complete (True if no open ends)
            - int: calculated score (if it were complete)
            - List[Meeple]: all meeples found on this feature
        """
        
        queue = deque([(start_pos, start_feature_index)])
        visited.add((start_pos, start_feature_index))
        
        is_complete = True
        meeples_on_feature: List[Meeple] = []
        tiles_in_feature: Set[Tuple[int, int]] = set()

        while queue:
            current_pos, current_feature_index = queue.popleft()
            
            if current_pos not in self.board:
                continue 

            current_tile = self.board[current_pos]
            tile_id = current_tile.tile_id
            tiles_in_feature.add(current_pos)
            
            current_feature = TILE_DEFINITIONS[tile_id]['features'][current_feature_index]
            
            for meeple in self.placed_meeples:
                if meeple.position == current_pos and meeple.feature_index == current_feature_index:
                    if meeple not in meeples_on_feature:
                        meeples_on_feature.append(meeple)

            rotation = current_tile.rotation // 90
            rotated_edges = [(edge_index + rotation) % 4 for edge_index in current_feature['edges']]
            
            for edge_index in rotated_edges:
                neighbor_pos_delta = ADJACENT_POS[edge_index]
                neighbor_pos = (current_pos[0] + neighbor_pos_delta[0], current_pos[1] + neighbor_pos_delta[1])
                
                if neighbor_pos not in self.board:
                    is_complete = False
                    continue

                neighbor_tile = self.board[neighbor_pos]
                neighbor_tile_id = neighbor_tile.tile_id
                neighbor_rotation = neighbor_tile.rotation // 90
                entry_edge_on_neighbor = OPPOSITE_EDGE[edge_index]

                found_connecting_feature = False
                for neighbor_feature_index, neighbor_feature in enumerate(TILE_DEFINITIONS[neighbor_tile_id]['features']):
                    if neighbor_feature['type'] != feature_type:
                        continue

                    neighbor_rotated_edges = [(e + neighbor_rotation) % 4 for e in neighbor_feature['edges']]
                    
                    if entry_edge_on_neighbor in neighbor_rotated_edges:
                        neighbor_visit_key = (neighbor_pos, neighbor_feature_index)
                        
                        if neighbor_visit_key not in visited:
                            visited.add(neighbor_visit_key)
                            queue.append(neighbor_visit_key)
                            
                        found_connecting_feature = True
                        break
                
                # If no connecting feature was found on the neighbor tile, it's a "soft" close.
                # This path is closed, but it doesn't make the feature incomplete.

        total_score = 0
        if feature_type == 'road':
            total_score = len(tiles_in_feature)
        elif feature_type == 'castle':
            for pos in tiles_in_feature:
                tile_id = self.board[pos].tile_id
                total_score += 2 # 2 points per tile
                if TILE_DEFINITIONS[tile_id]['flag']:
                    total_score += 2 # 2 extra points for shield
        
        return is_complete, total_score, meeples_on_feature

    def _traverse_field(self, start_farmer: Meeple, visited_farmers: Set[Meeple]) -> Tuple[List[Meeple], int]:
        """
        Performs a BFS traversal to find all connected field segments,
        all farmers in that field, and all completed cities it touches.
        """
        farmers_in_this_field: List[Meeple] = []
        
        visited_segments: Set[Tuple[Tuple[int, int], int]] = set()
        queue = deque([(start_farmer.position, start_farmer.feature_index)])
        visited_segments.add((start_farmer.position, start_farmer.feature_index))
        
        # This set is now LOCAL, just for this one field's report.
        touched_completed_cities: Set[frozenset[Tuple[Tuple[int, int], int]]] = set()

        while queue:
            pos, f_idx = queue.popleft()
            
            if pos not in self.board: continue
            tile = self.board[pos]
            tile_features = TILE_DEFINITIONS[tile.tile_id]['features']
            feature = tile_features[f_idx]
            rotation = tile.rotation // 90
            
            # --- 1. Find all farmers on this segment ---
            for farmer in self.placed_meeples:
                if farmer.role == 'farmer' and farmer.position == pos and farmer.feature_index == f_idx:
                    if farmer not in farmers_in_this_field:
                        farmers_in_this_field.append(farmer)
                    visited_farmers.add(farmer) # Mark as globally processed

            # --- 2. (CORRECTED) Find adjacent completed cities ---
            if 'adj_cities' in feature:
                for city_f_idx in feature['adj_cities']:
                    if tile_features[city_f_idx]['type'] != 'castle':
                        continue
                        
                    city_segment_key = (pos, city_f_idx)
                    
                    # --- THIS IS THE FIX ---
                    # Check the master list *before* traversing.
                    if city_segment_key in self.processed_city_segments:
                        continue # This city has already been checked.
                    # --- END FIX ---

                    # This is a new city. Traverse it.
                    city_segments_visited: Set[Tuple[int, int, int]] = set()
                    is_complete, _, _ = self._traverse_feature(pos, city_f_idx, 'castle', city_segments_visited)
                    
                    # Add ALL segments of this city to the master list
                    # so we never check it again, from any angle.
                    self.processed_city_segments.update(city_segments_visited)
                    
                    if is_complete:
                        # Add the unique city key to our LOCAL set
                        city_key = frozenset(city_segments_visited)
                        touched_completed_cities.add(city_key)
            
            # --- 3. (CORRECTED) Find neighboring field segments (Edge-Based Logic) ---
            
            # Use a set to track edges we've already processed for this segment
            # to avoid redundant neighbor checks if multiple points are on the same edge.
            processed_edges_for_segment: Set[int] = set()

            for point in feature['points']:
                unrotated_edge_idx = FIELD_POINT_ADJACENT_EDGE[point]
                actual_edge = (unrotated_edge_idx + rotation) % 4

                # Skip if we already checked this edge for this tile segment
                if actual_edge in processed_edges_for_segment:
                    continue
                
                processed_edges_for_segment.add(actual_edge) # Mark edge as processed

                # Find neighbor info based on the edge we are exiting
                neighbor_delta = ADJACENT_POS[actual_edge]
                neighbor_pos = (pos[0] + neighbor_delta[0], pos[1] + neighbor_delta[1])

                if neighbor_pos not in self.board:
                    continue # Off-board, connection stops here

                neighbor_tile = self.board[neighbor_pos]
                neighbor_tile_id = neighbor_tile.tile_id
                neighbor_rotation = neighbor_tile.rotation // 90
                entry_edge_on_neighbor = OPPOSITE_EDGE[actual_edge]

                # Find the connecting field feature on the neighbor tile
                found_connecting_feature = False
                for neighbor_f_idx, neighbor_feat in enumerate(TILE_DEFINITIONS[neighbor_tile_id]['features']):
                    if neighbor_feat['type'] != 'field':
                        continue

                    # Check if this neighbor field feature touches the entry edge
                    neighbor_touches_entry_edge = False
                    for neighbor_point in neighbor_feat['points']:
                        neighbor_unrotated_edge = FIELD_POINT_ADJACENT_EDGE[neighbor_point]
                        neighbor_actual_edge = (neighbor_unrotated_edge + neighbor_rotation) % 4
                        
                        # We only care if it touches the edge we came in from
                        if neighbor_actual_edge == entry_edge_on_neighbor:
                            neighbor_touches_entry_edge = True
                            break 
                            
                    if neighbor_touches_entry_edge:
                        # Found the connecting feature!
                        neighbor_key = (neighbor_pos, neighbor_f_idx)
                        if neighbor_key not in visited_segments:
                            visited_segments.add(neighbor_key)
                            queue.append(neighbor_key)
                        
                        found_connecting_feature = True
                        break 
        
        return farmers_in_this_field, len(touched_completed_cities)

    def _score_fields(self):
        """
        Finds all farmers, groups them by field, determines majority,
        and awards points for completed cities.
        """
        print("--- Scoring Fields ---")
        visited_farmers: Set[Meeple] = set()
        all_farmers = [m for m in self.placed_meeples if m.role == 'farmer']
        self.processed_city_segments: Set[Tuple[int, int, int]] = set()

        for farmer in all_farmers:
            if farmer in visited_farmers:
                continue
            
            print(f"Scoring new field starting with farmer at {farmer.position}")
            farmers_in_field, num_completed_cities = self._traverse_field(farmer, visited_farmers)
            
            if num_completed_cities == 0:
                print(f"Field has 0 completed cities. No points.")
                continue

            score_per_winner = num_completed_cities * 3
            
            if not farmers_in_field:
                continue

            player_meeple_count = {1: 0, 2: 0}
            for f in farmers_in_field:
                player_meeple_count[f.player_id] += 1
            
            max_meeples = max(player_meeple_count.values())
            
            if max_meeples > 0:
                for player_id, count in player_meeple_count.items():
                    if count == max_meeples:
                        print(f"Player {player_id} has majority/tie ({count} meeples) and gets {score_per_winner} points.")
                        self.scores[player_id] += score_per_winner

    def _handle_end_game(self):
        """Sets game state to over and triggers final scoring."""
        self.game_state = "GAME_OVER"
        print("--- FINAL SCORING ---")
        
        # --- Step 1: Score incomplete roads, castles, and monasteries ---
        for meeple in list(self.placed_meeples):
            if meeple.role == 'farmer':
                continue # Skip farmers, they are scored last
            
            # TODO: Implement proper incomplete scoring logic here
            if meeple.role == 'knight':
                # Simplified scoring:
                self.scores[meeple.player_id] += 1 
                print(f"Player {meeple.player_id} gets 1 placeholder point for incomplete knight.")
            elif meeple.role == 'robber':
                # Simplified scoring:
                self.scores[meeple.player_id] += 1
                print(f"Player {meeple.player_id} gets 1 placeholder point for incomplete robber.")
            elif meeple.role == 'monk':
                score = 1
                pos = meeple.position
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        if (pos[0] + dx, pos[1] + dy) in self.board:
                            score += 1
                print(f"Player {meeple.player_id} gets {score} points for incomplete monk.")
                self.scores[meeple.player_id] += score
            
            self._return_meeple(meeple)

        # --- Step 2: Score fields (farmers) ---
        self._score_fields()

        # --- Step 3: (Optional) Return farmers ---
        for meeple in list(self.placed_meeples):
            if meeple.role == 'farmer':
                self._return_meeple(meeple)
                
        print(f"--- FINAL SCORES: P1: {self.scores[1]} | P2: {self.scores[2]} ---")