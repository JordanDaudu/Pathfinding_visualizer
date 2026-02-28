"""Static educational metadata for each algorithm.

The renderer reads this dictionary to populate the theory panel. Keeping the
content here makes it easy to add a new algorithm in two steps:

1. drop its implementation file into ``algorithms/``
2. add its UI / teaching metadata here
"""

ALGORITHM_INFO = {
    "BFS": {
        "display_name": "Breadth-First Search",
        "time_complexity": "O(V + E)",
        "space_complexity": "O(V)",
        "optimal": "Yes (unweighted only)",
        "uses_weights": "No",
        "supports_negative_weights": False,
        "negative_weight_warning": (
            "BFS ignores weights entirely, so negative-weight cells do not change its decisions."
        ),
        "description": (
            "Explores the graph level by level. It ignores tile weights and "
            "guarantees the shortest path only when every move has equal cost."
        ),
        "grid_note": "On this grid, V = cells and E = valid neighbor connections.",
    },
    "DFS": {
        "display_name": "Depth-First Search",
        "time_complexity": "O(V + E)",
        "space_complexity": "O(V)",
        "optimal": "No",
        "uses_weights": "No",
        "supports_negative_weights": False,
        "negative_weight_warning": (
            "DFS ignores weights entirely, so negative-weight cells do not change its decisions."
        ),
        "description": (
            "Explores deeply before backtracking. It is useful for traversal and "
            "reachability, but it does not guarantee the shortest or cheapest path."
        ),
        "grid_note": "DFS ignores tile weights in this visualizer.",
    },
    "Dijkstra": {
        "display_name": "Dijkstra's Algorithm",
        "time_complexity": "O((V + E) log V)",
        "space_complexity": "O(V)",
        "optimal": "Yes (non-negative weights)",
        "uses_weights": "Yes",
        "supports_negative_weights": False,
        "negative_weight_warning": (
            "Dijkstra is not guaranteed correct when any reachable edge has a negative cost."
        ),
        "description": (
            "Expands the currently cheapest path first. It respects tile weights and "
            "finds the minimum-cost path when all edge weights are non-negative."
        ),
        "grid_note": "Moving into a cell costs that cell's displayed weight.",
    },
    "Bellman-Ford": {
        "display_name": "Bellman-Ford",
        "time_complexity": "O(VE)",
        "space_complexity": "O(V)",
        "optimal": "Yes (supports negative weights)",
        "uses_weights": "Yes",
        "supports_negative_weights": True,
        "negative_weight_warning": "",
        "description": (
            "Relaxes every edge repeatedly. It is slower than Dijkstra here, but it is "
            "valuable because it still works with negative weights and can detect "
            "negative cycles."
        ),
        "grid_note": (
            "If a reachable negative cycle can still reach the goal, there is no finite "
            "shortest path."
        ),
    },
    "A*": {
        "display_name": "A* Search",
        "time_complexity": "Worst case: O((V + E) log V)",
        "space_complexity": "O(V)",
        "optimal": "Yes (with admissible heuristic)",
        "uses_weights": "Yes",
        "supports_negative_weights": False,
        "negative_weight_warning": (
            "This A* setup uses a Manhattan heuristic that is only safe when all move costs stay positive."
        ),
        "description": (
            "Uses the path cost so far plus a heuristic estimate to the goal. In this "
            "project it uses Manhattan distance on a 4-direction weighted grid."
        ),
        "grid_note": (
            "The Manhattan heuristic stays admissible only because positive cells cost at least 1."
        ),
    },
    "IDA*": {
        "display_name": "Iterative Deepening A*",
        "time_complexity": "Exponential worst case",
        "space_complexity": "O(d)",
        "optimal": "Yes (with admissible heuristic)",
        "uses_weights": "Yes",
        "supports_negative_weights": False,
        "negative_weight_warning": (
            "IDA* uses the same Manhattan heuristic as A*, so negative weights break its correctness guarantees."
        ),
        "description": (
            "Combines depth-first traversal with A*-style cost bounds. It uses much less "
            "memory than A*, but may revisit many states across iterations."
        ),
        "grid_note": "IDA* uses the same Manhattan heuristic as A* in this visualizer.",
    },
    "Greedy Best-First": {
        "display_name": "Greedy Best-First Search",
        "time_complexity": "Often O((V + E) log V)",
        "space_complexity": "O(V)",
        "optimal": "No",
        "uses_weights": "No (heuristic only)",
        "supports_negative_weights": False,
        "negative_weight_warning": (
            "Greedy Best-First ignores path cost and weights, so negative-weight cells do not improve its decisions."
        ),
        "description": (
            "Chooses the node that appears closest to the goal according to the heuristic. "
            "It can look fast and focused, but it does not guarantee the cheapest or shortest path."
        ),
        "grid_note": (
            "This implementation uses Manhattan distance only. It ignores accumulated path cost."
        ),
    },
}