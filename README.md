# Pathfinding Visualizer

A desktop **pathfinding and graph-search visualizer** built with **Python** and **pygame**.

It lets you construct a weighted grid, place a start and end node, and watch multiple algorithms explore the graph step by step. The project is designed both as a learning tool and as a clean, extensible codebase for experimenting with pathfinding behavior, heuristics, and weighted traversal.

![Pathfinding Visualizer Screenshot](assets/1.png)

## ✨ Highlights

- 7 pathfinding / graph-search algorithms
- Positive and negative tile weights
- Bellman-Ford negative-cycle detection
- Optional debug overlay for internal algorithm state
- Responsive windowed UI with fullscreen toggle
- Modular project structure for future extension

## 📚 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Controls](#-controls)
- [How the Visualizer Works](#-how-the-visualizer-works)
- [Debug Overlay](#-debug-overlay)
- [Algorithms Included](#-algorithms-included)
- [Why Greedy Best-First Search is Included](#-why-greedy-best-first-search-is-included)
- [License](#-license)

## 🚀 Features

- **BFS**
- **DFS**
- **Dijkstra**
- **Bellman-Ford**
- **A\***
- **IDA\***
- **Greedy Best-First Search**
- Positive and negative tile weights
- Bellman-Ford negative-cycle detection
- Optional debug overlay showing:
  - tracked node values
  - predecessor arrows
  - improvement flashes
  - finalized nodes
  - relaxation counts
- Responsive windowed UI
- Fullscreen toggle

## 📁 Project Structure

```text
Pathfinding_visualizer/
├─ main.py                  # simple entry point
├─ app.py                   # event loop and app controller
├─ renderer.py              # all drawing code
├─ grid.py                  # board state and graph helpers
├─ models.py                # enums and data containers
├─ config.py                # constants and responsive layout math
├─ algorithm_info.py        # theory text shown in the side panel
├─ algorithms/
│  ├─ __init__.py           # auto-imports algorithms so they self-register
│  ├─ base.py               # registry and shared generator types
│  ├─ common.py             # shared helper functions
│  ├─ bfs.py
│  ├─ dfs.py
│  ├─ dijkstra.py
│  ├─ bellman_ford.py
│  ├─ astar.py
│  ├─ greedy_best_first.py
│  └─ ida_star.py
├─ requirements.txt         # runtime dependency list
├─ README.md
├─ LICENSE
└─ .gitignore
```

## 🛠 Installation

1. Install **Python 3.10+**
2. Open a terminal in the project folder
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the app:

```bash
python main.py
```

## 🎮 Controls

### Algorithm Selection

- `1` BFS
- `2` DFS
- `3` Dijkstra
- `4` Bellman-Ford
- `5` A*
- `6` IDA*
- `7` Greedy Best-First Search

### Editing Tools

- `S` place or move the **Start** node
- `E` place or move the **End** node
- `W` wall mode
- `T` weight mode
- `D` erase mode

### Running and Resetting

- `Space` run the selected algorithm
- `C` clear only the current search result
- `R` reset the entire board

### View Controls

- `[` / `]` decrease or increase the weight brush
- `Up` / `Down` change animation speed
- `Tab` toggle the debug overlay
- `F11` toggle fullscreen
- drag the window edges to resize

### Mouse

- **Left-click** applies the selected tool
- **Left-click + drag** paints walls, erases, or applies weights continuously
- **Right-click** fully erases a cell

## 🧠 How the Visualizer Works

### Grid Model

The board is treated as an **implicit graph**:

- each traversable cell is a **node**
- each 4-direction move is an **edge**
- the cost of moving into a cell is that cell’s **weight**

### Cell Colors

- **Dark gray**: empty / default-cost cell
- **Black**: wall
- **Green**: start
- **Red**: end
- **Blue**: frontier
- **Light blue**: visited
- **Yellow**: final chosen path
- **Warm red tint**: negative-weight cell
- **Cool blue tint**: positive-weight cell above `1`

### Weight Rules

- weights range from `-9` to `9`
- `0` is intentionally not allowed
- weight `1` is the default traversal cost
- painting a tile with weight `1` makes it look like a normal cell again
- start, end, and wall cells cannot be weighted

## 🔍 Debug Overlay

Press `Tab` to toggle the debug overlay on or off.

When enabled, the app can show internal algorithm state directly on the grid:

- **center number** → tracked node value
- **arrow** → current predecessor / parent node
- **purple outline** → the node’s tracked value just improved
- **cyan outline** → the node has been finalized by algorithms such as Dijkstra or A*
- **small corner number** → how many times the node has been relaxed

This overlay is especially useful for:

- **Dijkstra**
- **Bellman-Ford**
- **A\***
- **IDA\***
- **Greedy Best-First Search**

### Important Note About Overlay Values

The center number does **not** always mean the same thing for every algorithm:

- **Dijkstra / Bellman-Ford / A\*** → current best known path cost
- **Greedy Best-First Search** → discovered search depth / tracked visualization value, **not** an optimal weighted path cost
- **BFS / DFS** → overlay information is less important because these algorithms are not weight-driven in this visualizer

## 🧮 Algorithms Included

| Algorithm | Uses Weights | Optimal | Supports Negative Weights | Notes |
|---|---:|---:|---:|---|
| BFS | No | Yes (unweighted only) | No | Explores in layers |
| DFS | No | No | No | Good for traversal demos |
| Dijkstra | Yes | Yes (non-negative only) | No | Strong weighted baseline |
| Bellman-Ford | Yes | Yes | Yes | Detects negative cycles |
| A* | Yes | Yes (with valid heuristic) | No | Uses path cost + Manhattan heuristic |
| IDA* | Yes | Yes (with valid heuristic) | No | Lower memory usage, often slower in practice |
| Greedy Best-First | No (heuristic only) | No | No | Fast-looking, but not reliable for optimal paths |

### Quick Notes

#### BFS
- ignores weights
- explores in layers
- optimal only when every move has equal cost

#### DFS
- ignores weights
- explores deeply before backtracking
- useful for traversal demos, not for optimal paths

#### Dijkstra
- uses weights
- finds the minimum-cost path when all reachable edges are non-negative
- a good baseline for weighted shortest-path comparison

#### Bellman-Ford
- uses weights
- supports negative weights
- can detect a reachable negative cycle that can still reach the goal
- slower than Dijkstra, but more general

#### A*
- uses weights plus a Manhattan heuristic
- often reaches the goal faster than Dijkstra on positive-cost grids
- not guaranteed correct with negative weights in this setup

#### IDA*
- uses a heuristic like A*
- uses much less memory than A*
- can revisit many states, so it is often slower in practice

#### Greedy Best-First Search
- uses the Manhattan heuristic only
- does **not** use accumulated path cost when choosing what to explore next
- often looks fast and focused
- does **not** guarantee the shortest path
- does **not** guarantee the cheapest path
- especially useful as a visual comparison against A*

## 🎯 Why Greedy Best-First Search is Included

Greedy Best-First Search is included because it clearly highlights the difference between:

- **A\*** → path cost so far + heuristic
- **Greedy Best-First** → heuristic only

That makes it easy to see how a search can appear efficient visually while still making poor decisions on weighted maps.

## 📄 License

This project is released under the **MIT License**. See `LICENSE` for details.
