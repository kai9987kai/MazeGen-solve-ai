# Maze Forge Studio — Procedural Maze & Pathfinding Lab

[![HTML5](https://img.shields.io/badge/HTML5-Canvas%202D-E34F26?logo=html5&logoColor=white)](webversion.html)
[![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?logo=javascript&logoColor=black)](webversion.html)
[![Python](https://img.shields.io/badge/Python-Tkinter-3776AB?logo=python&logoColor=white)](maze.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Maze Forge Studio** is an interactive, dependency-free procedural maze generator, pathfinding visualizer, playable puzzle and graph-analysis workbench. Explore how different algorithms shape maze topology, compare shortest-path and weighted-cost searches, edit passages, and export reproducible environments.

The browser edition brings the original MazeGen-solve-ai Python experiments into a modern, self-contained HTML application. The original desktop scripts remain available.

**[Download the standalone web application](https://raw.githubusercontent.com/kai9987kai/MazeGen-solve-ai/main/webversion.html)** · [Source code](webversion.html) · [Report an issue](https://github.com/kai9987kai/MazeGen-solve-ai/issues)

## Quick start

No package manager, build process, API key or server is required for the browser application.

1. Download [webversion.html](webversion.html) using GitHub's download button, or clone the repository:

   ```sh
   git clone https://github.com/kai9987kai/MazeGen-solve-ai.git
   cd MazeGen-solve-ai
   ```

2. Open `webversion.html` in a modern browser such as Chrome, Edge, Firefox or Safari.
3. Choose a generator, grid size, seed, terrain and endpoint mode.
4. Select **New maze** for a random seed or **Replay seed** to regenerate the current configuration.
5. Watch generation and search, play the maze, edit walls, compare generators or export the result.

The entire browser application is contained in `webversion.html`, with embedded CSS and JavaScript. It can run offline. For static hosting, serve that file directly or copy it to `index.html`. GitHub Pages deployment is not required for local use.

## Features

| Area | Capabilities |
| --- | --- |
| Procedural generation | Eight generators; reproducible text seeds; automatic or custom grid dimensions; dead-end braiding; two endpoint placement modes |
| Simulation | Animated generation and search; independent speed controls; pause/resume; single step; finish now; instant generation; optional automatic solving |
| Pathfinding | BFS, DFS, Dijkstra and A*; uniform or seeded weighted terrain; search and route overlays |
| Interactive gameplay | Keyboard, touch buttons and adjacent-cell click/tap movement; hints; progress and move statistics |
| Maze editing | Toggle internal walls; reject disconnected layouts; undo wall edits |
| Visualization | High-DPI responsive Canvas 2D; four palettes; distance, connectivity and terrain overlays; zoom, pan and fit/reset |
| Graph analytics | Dead ends, junctions, passages, independent cycles, reachability, maximum distance from entrance, route cost and timing |
| Comparison | Compare all eight generators with the same seed on an unbraided grid of up to 40 × 40 cells |
| Interoperability | Full-maze PNG, viewport PNG, SVG, versioned JSON import/export and seed copying |
| Developer API | Public JavaScript interface for generation, solving, serialization and state inspection |

## Maze generation algorithms

| Generator | Characteristics |
| --- | --- |
| Depth-first backtracker | Randomized depth-first traversal, often producing long, winding corridors |
| Randomized Prim | Expands a random frontier, typically producing more branching passages |
| Randomized Kruskal | Connects disjoint components by selecting randomized edges |
| Wilson | Loop-erased random walks for uniform spanning-tree generation |
| Growing tree | Mixed active-cell selection strategy |
| Binary tree | Directionally biased spanning-tree construction |
| Sidewinder | Row-oriented runs connected to adjacent rows |
| Eller | Row-by-row generation using connected sets |

Before braiding, a valid generated maze is a connected spanning tree: there is a unique simple path between any two cells. Braiding probabilistically opens additional passages at eligible dead ends, introducing alternative routes and cycles. The braid percentage is not a guaranteed percentage of cycles.

Choose **Opposite corners** or **Farthest boundary from entrance** to control endpoint placement. The latter uses unweighted graph distance from the fixed entrance, not an exhaustive graph-diameter calculation.

## Pathfinding algorithms

| Solver | Objective | Optimality |
| --- | --- | --- |
| Breadth-first search (BFS) | Fewest moves | Shortest path by edge count |
| Depth-first search (DFS) | Find a valid route | No shortest-path guarantee |
| Dijkstra | Minimize total traversal cost | Minimum cost with nonnegative edge weights |
| A* | Minimize cost using a Manhattan-distance heuristic | Minimum cost for the implemented four-neighbour grid and costs of at least 1 |

Uniform terrain assigns a cost of 1 per move. Weighted terrain assigns reproducible integer cell costs between 1 and 9; entering a cell incurs its cost. The entrance itself is not charged. BFS can therefore find fewer moves but a more expensive route than Dijkstra or A*.

The exploration overlay shows the search order, followed by the solution path. Solver compute time and generation elapsed time are distinct measurements; animated generation elapsed time includes animation overhead.

These are classical graph-search and procedural algorithms, rather than trained neural networks or reinforcement-learning policies.

## Controls and workflow

| Shortcut | Action |
| --- | --- |
| Space | Pause / resume |
| N | New maze with a fresh seed |
| S | Export PNG |
| F | Finish generation / solution |
| R | Replay current seed |
| Escape | Exit play or edit mode |
| Arrow keys / WASD | Move in play mode |

Drag to pan and scroll to zoom in view mode. In play mode, use directional controls or click/tap an adjacent cell. In edit mode, click near an internal wall; the application rejects edits that disconnect the graph. Use **Undo wall** to reverse a wall edit.

The viewport retains the current topology on resize by default. Enable **Regenerate when viewport resizes** in automatic sizing mode to restore resize-triggered generation.

## Architecture and graph model

The application is organized inside a single HTML file:

- **Interface:** semantic HTML controls, responsive CSS and keyboard/touch interaction.
- **Maze engine:** seeded pseudo-random generation, reciprocal four-bit wall masks, typed arrays and graph-neighbour traversal.
- **Search engine:** queue/stack traversal for BFS/DFS and a binary heap for Dijkstra/A*.
- **Simulation:** generator iterators and animation-frame scheduling; finish operations are chunked to reduce long UI stalls.
- **Renderer:** high-DPI Canvas 2D, viewport culling, palette and overlay selection.
- **Persistence:** versioned JSON topology, traversal costs and endpoints, with validation before replacing the active maze.

For a connected maze with V cells and E passages, the independent cycle count is E − V + 1. A perfect maze has E = V − 1 and zero independent cycles. BFS/DFS graph traversal is O(V + E); heap-based weighted search typically takes O((V + E) log V) time.

### Reproducibility and export formats

- **Seed replay:** reproduces the procedural baseline with the same seed, dimensions, algorithm, terrain, braiding and endpoint settings.
- **JSON:** preserves exact walls, traversal costs and endpoints, including manual edits. Version 1 uses the `maze-forge` format identifier. Import checks dimensions, wall symmetry, boundary rules, costs, endpoints and connectivity; files over 2 MB are rejected.
- **PNG:** raster image of the full maze, or export just the visible viewport.
- **SVG:** scalable vector representation suitable for design and documentation workflows.

Save JSON rather than only the seed when you need to retain edited topology.

### JavaScript API

Open the browser developer console after loading the application:

```js
const { Maze, solveMaze, serialize, deserialize } = window.MazeForge;

const maze = new Maze(20, 20, 'experiment-01', 'wilson', 'weighted');
for (const step of maze.generate()) {
  // Consume the generator to completion.
}
maze.placeEnds('far');

const bfs = solveMaze(maze, 'bfs');
const astar = solveMaze(maze, 'astar');
const dijkstra = solveMaze(maze, 'dijkstra');

console.log({
  bfsMoves: bfs.path.length - 1,
  astarCost: astar.cost,
  dijkstraCost: dijkstra.cost
});

const restored = deserialize(serialize(maze));
console.log(restored.analyse());
```

Additional API members: `MazeForge.algorithms`, `MazeForge.snapshot()` and `MazeForge.getState()`.

## Repository structure

| File | Purpose |
| --- | --- |
| [webversion.html](webversion.html) | Complete Maze Forge Studio browser application |
| [maze.py](maze.py) | Original Python/Tkinter randomized maze generator |
| [ai solver.py](ai%20solver.py) | Original Python/Tkinter random-walk bot experiment |
| [test_maze_forge.py](test_maze_forge.py) | Browser and graph-engine validation script |
| [MazeForge-README.md](MazeForge-README.md) | Supplementary Studio technical documentation (uses the original HTML filename) |
| [LICENSE](LICENSE) | MIT license |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Community guidelines |
| [SECURITY.md](SECURITY.md) | Security reporting policy |

A separate `StickFigureAlive-EvolutionStudio-v4.zip` archive is also present in the repository; it is not required to run Maze Forge.

## Original Python desktop edition

Requires Python 3 and Tkinter, plus a graphical desktop session. Some Linux distributions require the separate `python3-tk` package.

```sh
python maze.py
python "ai solver.py"
```

Both scripts generate a 51 × 51 maze and draw it with Tkinter. The solver script moves a bot randomly until it reaches the goal. It is a historical random-walk demonstration, not an efficient shortest-path solver, and has no fixed completion-time guarantee. Use the browser edition for deterministic generation and advanced search.

## Tests and validation

The included Python/Playwright test is designed to exercise:

- 120 generation configurations: eight algorithms, five grid sizes and three seeds.
- Deterministic regeneration, spanning-tree invariants and connected braided graphs.
- 480 solver routes, legal movement, endpoint checks, BFS step optimality relative to DFS, and A*/Dijkstra cost agreement.
- 120 JSON round trips and malformed import rejection.
- Browser interactions: pause, step, finish, play, hint, edit, undo, exports, import, overlays, zoom, comparisons and responsive resizing.

Install the test dependencies:

```sh
python -m pip install playwright
python -m playwright install chromium
```

**Current checkout note:** the test script expects the original filename `MazeForgeStudio.html`, while the repository stores the application as `webversion.html`. Create a temporary local copy before running the test:

```sh
python -c "from pathlib import Path; import shutil; shutil.copyfile('webversion.html', 'MazeForgeStudio.html')"
python test_maze_forge.py
```

Run in a writable checkout; the test also writes screenshots and downloaded exports under `/tmp`, so Linux or WSL is recommended unless those paths are adapted for Windows. The test loads HTML into Chromium directly and uses system Chromium if available. The counts above describe the test suite's intended coverage, not a newly measured pass result or cross-browser certification.

## Limits and performance considerations

- Grid dimensions range from 4 to 200 cells per side, up to 40,000 cells.
- Large Wilson random walks can be slower than other generators.
- PNG exports are bounded to approximately 4K per side, including padding.
- Generator comparisons use a single seed and a maximum 40 × 40 unbraided grid. Timings depend on local hardware and browser conditions and are not controlled statistical benchmarks.
- Browser compatibility beyond the included Chromium test should be verified separately.

## Applications and future research

Maze Forge is suitable for exploring graph algorithms, procedural level design, puzzle creation, search visualization and reproducible navigation environments. Exported JSON can serve as a starting point for external game-development or AI-agent experiments.

Potential future directions include multi-seed benchmark distributions, partial-observation agents, dataset export for imitation learning, additional graph topologies, dynamic obstacles and integration with lightweight navigation policies. These are proposed extensions, not currently implemented features.

## Contributing

Issues and pull requests are welcome. For algorithm changes, include reproducible seeds, grid dimensions, expected invariants and tests. For UI changes, check keyboard interaction, export/import, resizing and existing controls.

See the [code of conduct](CODE_OF_CONDUCT.md) and [security policy](SECURITY.md).

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Kai Piper.

Developed by [Kai Piper](https://github.com/kai9987kai).
