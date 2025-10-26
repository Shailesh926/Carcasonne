# constants.py
from typing import Dict, Any

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCREEN_TITLE = "Carcassonne Game"
TILE_SIZE = 80
GRID_SIZE = 50

TILE_DEFINITIONS: Dict[int, Dict[str, Any]] = {
    # Tile ID: {edges: [N, E, S, W], special: "abbey" or None, flag: bool, count: int}
    0: {'edges': ["C", "R", "G", "R"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'road', 'edges': [1, 3], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [2, 7], 'adj_cities': [0], 'marker_pos': (20, 20)},
        {'type': 'field', 'points': [4, 5, 6, 3], 'adj_cities': [0], 'marker_pos': (-20, -20)},
    ]}, # Start Tile
    1: {'edges': ["G", "G", "G", "G"], 'special': "abbey", 'flag': False, 'count': 2, 'features': [
        {'type': 'monastery', 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [7, 4, 5, 6, 3, 2, 1, 0], 'marker_pos': (0, 30)},
    ]},
    2: {'edges': ["G", "G", "R", "G"], 'special': "abbey", 'flag': False, 'count': 4, 'features': [
        {'type': 'monastery', 'marker_pos': (0, 0)},
        {'type': 'road', 'edges': [2], 'marker_pos': (0, -30)},
        {'type': 'field', 'points': [4, 5, 6, 3, 7, 0, 1, 2], 'marker_pos': (0, 30)},
    ]},
    3: {'edges': ["C", "C", "C", "C"], 'special': None, 'flag': True, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1, 2, 3], 'marker_pos': (0, 0)},
    ]},
    4: {'edges': ["C", "C", "G", "C"], 'special': None, 'flag': True, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3], 'marker_pos': (0, 15)},
        {'type': 'field', 'points': [4, 5], 'adj_cities': [0], 'marker_pos': (0, -30)},
    ]},
    5: {'edges': ["C", "C", "G", "C"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3], 'marker_pos': (0, 15)},
        {'type': 'field', 'points': [4, 5], 'adj_cities': [0], 'marker_pos': (0, -30)},
    ]},
    6: {'edges': ["C", "C", "R", "C"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3], 'marker_pos': (0, 15)},
        {'type': 'road', 'edges': [2], 'marker_pos': (0, -30)}, # NOTE: Added this missing road
        {'type': 'field', 'points': [4], 'adj_cities': [0], 'marker_pos': (20, -25)},
        {'type': 'field', 'points': [5], 'adj_cities': [0], 'marker_pos': (-20, -25)},
    ]},
    7: {'edges': ["C", "C", "R", "C"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0, 1, 3], 'marker_pos': (0, 15)},
        {'type': 'road', 'edges': [2], 'marker_pos': (0, -30)}, # NOTE: Added this missing road
        {'type': 'field', 'points': [4], 'adj_cities': [0], 'marker_pos': (20, -25)},
        {'type': 'field', 'points': [5], 'adj_cities': [0], 'marker_pos': (-20, -25)},
    ]},
    8: {'edges': ["C", "C", "G", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [0, 1], 'marker_pos': (20, 30)},
        {'type': 'field', 'points': [4, 5, 6, 7], 'adj_cities': [0], 'marker_pos': (0, -20)},
    ]},
    9: {'edges': ["C", "C", "G", "G"], 'special': None, 'flag': True, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0, 1], 'marker_pos': (20, 30)},
        {'type': 'field', 'points': [4, 5, 6, 7], 'adj_cities': [0], 'marker_pos': (0, -20)},
    ]},
    10: {'edges': ["C", "G", "R", "R"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'road', 'edges': [2, 3], 'marker_pos': (0, -30)},
        {'type': 'field', 'points': [4, 2, 3, 7], 'adj_cities': [0], 'marker_pos': (20, -20)},
        {'type': 'field', 'points': [5, 6], 'marker_pos': (-20, -20)},
    ]},
    11: {'edges': ["C", "C", "R", "R"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0, 1], 'marker_pos': (20, 30)},
        {'type': 'road', 'edges': [2, 3], 'marker_pos': (0, -30)},
        {'type': 'field', 'points': [4, 7], 'adj_cities': [0], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [5, 6], 'marker_pos': (-20, -20)},
    ]},
    12: {'edges': ["G", "C", "G", "C"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [1, 3], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [0, 1], 'adj_cities': [0], 'marker_pos': (0, 30)},
        {'type': 'field', 'points': [5, 4], 'adj_cities': [0], 'marker_pos': (0, -30)},
    ]},
    13: {'edges': ["G", "C", "G", "C"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [1, 3], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [0 ,1], 'adj_cities': [0], 'marker_pos': (0, 30)},
        {'type': 'field', 'points': [5, 4], 'adj_cities': [0], 'marker_pos': (0, -30)},
    ]},
    14: {'edges': ["C", "C", "G", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'castle', 'edges': [1], 'marker_pos': (30, 0)},
        {'type': 'field', 'points': [4, 5, 6, 7], 'adj_cities': [0, 1], 'marker_pos': (-15, -15)},
    ]},
    15: {'edges': ["C", "G", "C", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'castle', 'edges': [2], 'marker_pos': (0, -30)},
        {'type': 'field', 'points': [2, 3, 6, 7], 'adj_cities': [0, 1], 'marker_pos': (0, 0)},
    ]},
    16: {'edges': ["C", "G", "G", "G"], 'special': None, 'flag': False, 'count': 8, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'field', 'points': [2, 3, 6, 7, 4, 5], 'adj_cities': [0], 'marker_pos': (0, -15)},
    ]},
    17: {'edges': ["C", "R", "R", "G"], 'special': None, 'flag': False, 'count': 4, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'road', 'edges': [1, 2], 'marker_pos': (30, 0)},
        {'type': 'field', 'points': [2, 5, 6, 7], 'adj_cities': [0], 'marker_pos': (-20, 0)},
        {'type': 'field', 'points': [3, 4], 'marker_pos': (30, -25)},
    ]},
    18: {'edges': ["C", "G", "R", "R"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'road', 'edges': [2, 3], 'marker_pos': (0, -30)},
        {'type': 'field', 'points': [2, 3, 4, 7], 'adj_cities': [0], 'marker_pos': (20, -20)},
        {'type': 'field', 'points': [5, 6], 'marker_pos': (-30, -30)},
    ]},
    19: {'edges': ["C", "R", "R", "R"], 'special': None, 'flag': False, 'count': 1, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'road', 'edges': [1, 2, 3], 'marker_pos': (0, -10)},
        {'type': 'field', 'points': [2, 7], 'adj_cities': [0], 'marker_pos': (20, 20)},
        {'type': 'field', 'points': [3, 4], 'marker_pos': (20, -20)},
        {'type': 'field', 'points': [5, 6], 'marker_pos': (-20, -20)},
    ]},
    20: {'edges': ["C", "R", "G", "R"], 'special': None, 'flag': True, 'count': 2, 'features': [
        {'type': 'castle', 'edges': [0], 'marker_pos': (0, 30)},
        {'type': 'road', 'edges': [1, 3], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [2, 7], 'adj_cities': [0], 'marker_pos': (20, 20)},
        {'type': 'field', 'points': [4, 3, 6, 5], 'adj_cities': [0], 'marker_pos': (-20, -20)},
    ]},
    21: {'edges': ["R", "G", "R", "G"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'road', 'edges': [0, 2], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [1, 3, 2, 4], 'marker_pos': (25, 0)},
        {'type': 'field', 'points': [0, 5, 6, 7], 'marker_pos': (-25, 0)},
    ]},
    22: {'edges': ["G", "R", "R", "G"], 'special': None, 'flag': False, 'count': 2, 'features': [
        {'type': 'road', 'edges': [1, 2], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [3, 4], 'marker_pos': (30, -25)},
        {'type': 'field', 'points': [0, 1, 2, 5, 6, 7], 'marker_pos': (-15, 15)},
    ]},
    23: {'edges': ["G", "R", "R", "R"], 'special': None, 'flag': False, 'count': 3, 'features': [
        {'type': 'road', 'edges': [1, 2, 3], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [0, 1, 2, 7], 'marker_pos': (20, 20)},
        {'type': 'field', 'points': [4, 3], 'marker_pos': (20, -20)},
        {'type': 'field', 'points': [5, 6], 'marker_pos': (-20, -20)},
    ]},
    24: {'edges': ["R", "R", "R", "R"], 'special': None, 'flag': False, 'count': 9, 'features': [
        {'type': 'road', 'edges': [0, 1, 2, 3], 'marker_pos': (0, 0)},
        {'type': 'field', 'points': [0, 7], 'marker_pos': (-20, 20)},
        {'type': 'field', 'points': [2, 1], 'marker_pos': (20, 20)},
        {'type': 'field', 'points': [4, 3], 'marker_pos': (20, -20)},
        {'type': 'field', 'points': [5, 6], 'marker_pos': (-20, -20)},
    ]},
}
OPPOSITE_EDGE = {0: 2, 1: 3, 2: 0, 3: 1} 

ADJACENT_POS = {
    0: (0, 1),  # North
    1: (1, 0),  # East
    2: (0, -1), # South
    3: (-1, 0)  # West
}

FIELD_POINT_CONNECTIONS = {
    0: 5, 1: 4,  # North edge points (0,1) -> South edge points (5,4)
    2: 7, 3: 6,  # East edge points (2,3) -> West edge points (7,6)
    4: 1, 5: 0,  # South edge points (4,5) -> North edge points (1,0)
    6: 3, 7: 2   # West edge points (6,7) -> East edge points (3,2)
}

# Maps a field point to the edge index (0-3) it lies on
FIELD_POINT_ADJACENT_EDGE = {
    0: 0, 1: 0, # North
    2: 1, 3: 1, # East
    4: 2, 5: 2, # South
    6: 3, 7: 3  # West
}

# Maps an edge index (0-3) to the set of field points on it
FIELD_POINTS_ON_EDGE = {
    0: {0, 1}, # North
    1: {2, 3}, # East
    2: {4, 5}, # South
    3: {6, 7}  # West
}
