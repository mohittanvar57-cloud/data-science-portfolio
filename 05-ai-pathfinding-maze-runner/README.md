# AI Pathfinding Maze Runner & Arcade Showcase
[![Play Live Game](https://img.shields.io/badge/Play_Live_Game-GitHub_Pages-2563eb?style=for-the-badge&logo=github&logoColor=white)](https://mohittanvar57-cloud.github.io/data-science-portfolio/05-ai-pathfinding-maze-runner/)

An interactive Pac-Man–style arcade game and Python Data Structures & Algorithms (DSA) benchmark demonstrating real-time **A\* (A-Star)**, **Breadth-First Search (BFS)**, and **Predictive Ambush** enemy pathfinding with a live search-tree overlay.

## Core Algorithms & Complexity
| AI Agent | Search Algorithm | Time Complexity | Behavior |
| :--- | :--- | :--- | :--- |
| **Red Bot** | A\* Search (Manhattan Heuristic) | $O(E \log V)$ | Computes optimal shortest path using $f(n) = g(n) + h(n)$ |
| **Pink Bot** | Breadth-First Search (BFS) | $O(V + E)$ | Explores unweighted grid layers uniformly |
| **Cyan Bot** | Predictive Vector Ambush | $O(E \log V)$ | Targets 3 tiles ahead of the player's velocity vector |

## Additional Game Built on External Platform
* **Game Title:** RUN ON
* **Platform & Live Link:**  https://mohittanvar57-cloud.github.io/data-science-portfolio/05-ai-pathfinding-maze-runner/
 **Mechanics Implemented:** Event-driven collision detection, score tracking, and progressive difficulty stages.
