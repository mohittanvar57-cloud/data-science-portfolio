"""
AI Pathfinding Maze Runner - Python Graph Search Engine (A* vs BFS)
Author: Mohit Kumar
Demonstrates Breadth-First Search (BFS) and A* (Manhattan Heuristic) shortest-path routing.
"""

from collections import deque
import heapq

MAZE = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]


def get_neighbors(grid, pos):
    rows, cols = len(grid), len(grid[0])
    r, c = pos
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
            yield (nr, nc)


def bfs_shortest_path(grid, start, goal):
    """Uninformed Breadth-First Search: O(V + E)."""
    queue = deque([(start, [start])])
    visited = {start}
    nodes_explored = 0

    while queue:
        current, path = queue.popleft()
        nodes_explored += 1
        if current == goal:
            return path, nodes_explored
        for neighbor in get_neighbors(grid, current):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return [], nodes_explored


def astar_shortest_path(grid, start, goal):
    """Informed A* Search with Manhattan Distance heuristic: O(E log V)."""
    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    open_heap = [(heuristic(start, goal), 0, start, [start])]
    visited = set()
    nodes_explored = 0

    while open_heap:
        _, g_cost, current, path = heapq.heappop(open_heap)
        if current in visited:
            continue
        visited.add(current)
        nodes_explored += 1

        if current == goal:
            return path, nodes_explored

        for neighbor in get_neighbors(grid, current):
            if neighbor not in visited:
                new_g = g_cost + 1
                f_score = new_g + heuristic(neighbor, goal)
                heapq.heappush(open_heap, (f_score, new_g, neighbor, path + [neighbor]))
    return [], nodes_explored


def render_maze_with_path(grid, path, start, goal):
    path_set = set(path)
    for r, row in enumerate(grid):
        line = []
        for c, val in enumerate(row):
            if (r, c) == start:
                line.append("G")  # Ghost AI
            elif (r, c) == goal:
                line.append("P")  # Player
            elif (r, c) in path_set:
                line.append("*")  # Shortest Path
            elif val == 1:
                line.append("#")
            else:
                line.append(".")
        print(" ".join(line))


if __name__ == "__main__":
    ghost_pos = (1, 1)
    player_pos = (5, 9)

    bfs_path, bfs_nodes = bfs_shortest_path(MAZE, ghost_pos, player_pos)
    astar_path, astar_nodes = astar_shortest_path(MAZE, ghost_pos, player_pos)

    print("=== AI Pathfinding Benchmark (BFS vs. A*) ===")
    print(f"BFS   -> Path Length: {len(bfs_path) - 1} steps | Nodes Explored: {bfs_nodes}")
    print(f"A*    -> Path Length: {len(astar_path) - 1} steps | Nodes Explored: {astar_nodes}\n")
    render_maze_with_path(MAZE, astar_path, ghost_pos, player_pos)