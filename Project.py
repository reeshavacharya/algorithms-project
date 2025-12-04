# Project.py
#
# This script reads one of the maze files (tiny, small, rect, large),
# turns the grid of arrows into a directed graph, and then uses BFS
# to find a valid path from the top-left cell to the bullseye "O".
#
# Finally, it calls print_moves(...) so the output is in the exact
# format that verifyGraph.py expects.

import sys
import os
from collections import deque
from typing import Dict, List, Tuple, Optional

from print_path import print_moves  # provided helper to format the output nicely

# Directions are encoded as row/column steps.
# For example, "N" means "go up one row", "E" means "go right one column", etc.
DIRS = {
    "N":  (-1,  0),
    "NE": (-1,  1),
    "E":  ( 0,  1),
    "SE": ( 1,  1),
    "S":  ( 1,  0),
    "SW": ( 1, -1),
    "W":  ( 0, -1),
    "NW": (-1, -1),
}


class Node:
    """
    Tiny wrapper for a grid cell so we can treat each cell as a graph node.
    color  = 'R', 'B', or 'O' (for the bullseye)
    direction = which way the arrow points, or None for the bullseye
    """

    __slots__ = ("row", "col", "color", "direction")

    def __init__(self, row: int, col: int, color: str, direction: Optional[str]):
        self.row = row
        self.col = col
        self.color = color      # 'R', 'B', or 'O'
        self.direction = direction  # e.g., 'N', 'NE', ..., or None for 'O'

    def __hash__(self) -> int:
        # A node is uniquely identified by its position in the grid.
        return hash((self.row, self.col))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Node) and (self.row, self.col) == (other.row, other.col)

    def __repr__(self) -> str:
        return f"Node(r={self.row}, c={self.col}, color={self.color}, dir={self.direction})"


def parse_input_file(path: str) -> Tuple[int, int, List[List[str]]]:
    """
    Read the grid from the input file.

    The first line has:   rows cols
    The next 'rows' lines each contain 'cols' tokens such as:
        R-E, B-SW, ..., or O for the bullseye.
    """
    with open(path, "r") as f:
        first = f.readline().split()
        if len(first) != 2:
            raise ValueError("First line must contain two integers: rows cols")
        rows, cols = map(int, first)

        grid_tokens: List[List[str]] = []
        for _ in range(rows):
            line = f.readline()
            if not line:
                raise ValueError("Not enough rows in input file.")
            tokens = line.split()
            if len(tokens) != cols:
                raise ValueError(
                    f"Expected {cols} tokens, got {len(tokens)}: {tokens}"
                )
            grid_tokens.append(tokens)

    return rows, cols, grid_tokens


def build_nodes(rows: int, cols: int, grid_tokens: List[List[str]]):
    """
    Turn each grid cell into a Node object.
    The bottom-right cell should be 'O' (the bullseye).
    """
    nodes: List[List[Node]] = [[None] * cols for _ in range(rows)]
    bullseye: Optional[Node] = None

    for i in range(rows):
        for j in range(cols):
            token = grid_tokens[i][j]
            if token == "O":
                # Bullseye: no direction, just a special target node.
                node = Node(i, j, "O", None)
                bullseye = node
            else:
                # Regular arrow cell like "R-NE" or "B-SW".
                color, direction = token.split("-")
                node = Node(i, j, color, direction)
            nodes[i][j] = node

    if bullseye is None:
        raise ValueError("Bullseye 'O' not found in grid.")
    return nodes, bullseye


def build_adjacency_list(
    rows: int,
    cols: int,
    grid_tokens: List[List[str]],
    nodes: List[List[Node]],
    bullseye: Node,
) -> Dict[Node, List[Tuple[Node, int, str]]]:
    """
    Build the directed graph that corresponds to the puzzle rules.

    For each arrow cell u, we look along its direction (N, NE, E, etc.)
    and see which cells it can legally land on:
      - any opposite-colored arrow
      - or the bullseye 'O'

    For every such landing cell v, we add a directed edge:
        u -> v
    and record how many steps along the ray this move takes (step count)
    plus the direction used (string like "E" or "SW").
    """
    adj: Dict[Node, List[Tuple[Node, int, str]]] = {}

    # Set up an empty adjacency list for every node.
    for i in range(rows):
        for j in range(cols):
            adj[nodes[i][j]] = []

    # Now actually populate the edges according to the arrow rules.
    for i in range(rows):
        for j in range(cols):
            u = nodes[i][j]

            # The bullseye doesn't point anywhere, so it has no outgoing edges.
            if u is bullseye or u.direction is None:
                continue

            dr, dc = DIRS[u.direction]
            step = 1

            # Walk along the ray until we fall off the board.
            while True:
                ni = i + dr * step
                nj = j + dc * step

                if not (0 <= ni < rows and 0 <= nj < cols):
                    break  # we left the grid

                token = grid_tokens[ni][nj]
                v = nodes[ni][nj]

                if token == "O":
                    # We are allowed to stop on the bullseye.
                    adj[u].append((v, step, u.direction))
                    # Once we hit O, there is nothing beyond it.
                    break
                else:
                    color, _ = token.split("-")
                    if color != u.color:
                        # We can choose to stop when we hit the opposite color.
                        adj[u].append((v, step, u.direction))
                    # Either way, we keep scanning further along this direction.
                    # The rules say it doesn't have to be the first opposite color.

                step += 1

    return adj


def bfs_find_path(
    start: Node,
    target: Node,
    adj: Dict[Node, List[Tuple[Node, int, str]]],
) -> Optional[List[str]]:
    """
    Run a plain BFS on the graph to find a path from start to target.

    Because every move (edge) has the same "cost" (one move),
    BFS will automatically find a path with the fewest number of moves.

    Returns:
        A list like ['3E', '2SW', ...] if we can reach the bullseye,
        or None if there is no valid path.
    """
    q = deque([start])
    visited = {start}

    # parent[node] = (previous_node, step_count, direction_used)
    parent: Dict[Node, Tuple[Optional[Node], int, Optional[str]]] = {
        start: (None, 0, None)
    }

    while q:
        u = q.popleft()
        if u is target:
            break  # we reached the bullseye

        for v, step, direction in adj[u]:
            if v not in visited:
                visited.add(v)
                parent[v] = (u, step, direction)
                q.append(v)

    if target not in parent:
        # No way to reach the bullseye.
        return None

    # Walk backwards from the target to reconstruct the move sequence.
    moves_rev: List[str] = []
    cur = target
    while True:
        prev, step, direction = parent[cur]
        if prev is None:
            break  # we are back at the start
        moves_rev.append(f"{step}{direction}")  # e.g., "3E", "2SW"
        cur = prev

    # Reverse the list to get moves from start -> target.
    moves_rev.reverse()
    return moves_rev


def main():
    if len(sys.argv) != 2:
        print("Usage: python Project.py <graph_file.txt>")
        sys.exit(1)

    input_file = sys.argv[1]
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    # Turn the text input into a grid, then into Node objects.
    rows, cols, grid_tokens = parse_input_file(input_file)
    nodes, bullseye = build_nodes(rows, cols, grid_tokens)

    # Build the graph that respects the alternating-color + direction rules.
    adj = build_adjacency_list(rows, cols, grid_tokens, nodes, bullseye)

    # Start in the top-left corner.
    start = nodes[0][0]
    moves = bfs_find_path(start, bullseye, adj)

    if moves is None:
        print("No valid path found.")
        sys.exit(0)

    # Use the provided helper to write the moves in the expected format.
    print_moves(tuple(moves), "Reeshav Acharya", base_name)


if __name__ == "__main__":
    main()
