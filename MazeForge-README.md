# Maze Forge Studio

A standalone, dependency-free procedural maze generator and graph exploration workbench. Open `MazeForgeStudio.html` in a modern browser, or rename it `index.html` for static hosting. No server, external libraries, fonts, or network requests are required by the app.

## Usage
- Select a generator, seed, size, braid percentage and endpoint placement. **New maze** creates a new random seed; **Replay seed** regenerates with the current settings. The JSON export preserves the exact topology, including manual wall edits.
- Pause, single-step or finish generation. Auto solve is enabled by default; choose BFS, DFS, Dijkstra or A*. Generation and solver reveal have independent speed controls.
- Play with arrow keys/WASD or touch controls; hints show the next few cells. Edit mode toggles internal walls and rejects disconnected layouts. Undo reverses the last wall edit.
- Choose a theme, distance/connectivity/terrain overlay, pan or zoom. Export full-maze PNG, viewport PNG, SVG or JSON; import validates the graph before replacing the current maze.
- Compare the eight generators using one seed, unbraided, at up to 40 × 40. Timings are local observations, not statistically controlled benchmark claims.

## Technical model
A rectangular graph uses four reciprocal wall bits per cell and seeded 1–9 traversal costs (uniform by default). Unbraided generators create spanning trees. Braiding adds passages probabilistically to eligible dead ends; the percentage does not guarantee a particular cycle count. BFS minimizes moves; A* and Dijkstra minimize destination-cell traversal cost; DFS returns a valid route without an optimality guarantee. The distance heatmap shows unweighted distance from the entrance, not the graph diameter. The far endpoint mode selects the farthest boundary cell from the fixed entrance.

Limits: 4–200 cells on each side, up to 40,000 total. Large Wilson walks may take longer; animation is chunked, and PNG is bounded to roughly 4K per side. Viewport resize preserves the maze by default; optional resize regeneration restores the original behaviour. The solution speed multiplier now increases speed rather than slowing it down. Imported and edited topologies are exact in JSON, while seed replay only reproduces the procedural baseline.

## Validation
The included Python/Playwright test covers 120 generator configurations (eight generators, five grid sizes, three seeds), deterministic regeneration, tree invariants, connectivity after braiding, 480 solver routes, weighted A*/Dijkstra agreement, 120 JSON round trips, malformed import rejection and browser workflows. Run:

```sh
pip install playwright
python -m playwright install chromium
python test_maze_forge.py
```

The test uses installed system Chromium if available, otherwise Playwright Chromium. It loads the HTML contents directly into a browser document to avoid managed-environment restrictions on `file://` navigation. Browser coverage is Chromium, not every browser or mobile device.

A small public JavaScript API (`window.MazeForge`) exposes `Maze`, `solveMaze`, `serialize`, `deserialize`, `algorithms`, `snapshot()` and `getState()` for experimentation.
