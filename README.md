# Smart Campus AI Planning System

> **Showcase repository.** This page presents the project and its results. The source code is kept private and is **available on request**: email [jallohmohamedlamarana3@gmail.com](mailto:jallohmohamedlamarana3@gmail.com).

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Topics](https://img.shields.io/badge/AI-search%20·%20local%20search%20·%20CSP-0B2A5B)

Classic AI planning applied to a university campus: **finding the shortest walking route (UCS and A\*)**, **planning a multi-stop security tour (hill climbing)**, and **scheduling final exams without clashes (constraint satisfaction)**.

Group project for the Artificial Intelligence course, Islamic University of Madinah.
**Notebook:** available on request (see below).

## Team

| Member | Contribution |
|---|---|
| Abass Alhassan | Search algorithms and graph modelling |
| Samuel T Darblo | CSP formulation and solver engine |
| **Mohamed Lamarana Jalloh** | **Experiments, visualisations and report** |

## 1. Route finding: why cost-aware search matters

The campus is a weighted graph of **12 buildings and 19 walking paths**, with real x/y coordinates.

![Campus graph](figures/01_campus_graph.png)

Breadth-first search finds the route with the **fewest paths**, which is not always the **shortest walk**. From Engineering to the Student Centre, BFS takes the direct 190 m path, while UCS and A\* find the 175 m route via the cafeteria. This happens for **11 of the 66 building pairs**.

![BFS vs UCS](figures/02_bfs_vs_ucs_edge_trap.png)

**A\* with a straight-line (Euclidean) heuristic** finds the same optimal routes as UCS while exploring fewer buildings:

| Test case | UCS nodes expanded | A\* nodes expanded | Path cost |
|---|---:|---:|---:|
| CS → Library (local) | 3 | 2 | 115 m |
| Engineering → Student Centre (edge trap) | 6 | 3 | 175 m |
| North Parking → Sports (diagonal) | 12 | 7 (**42% fewer**) | 445 m |

- The Euclidean heuristic is **proven admissible and consistent**: every path weight is at least the straight-line distance.
- **Manhattan distance is not admissible here**: it overestimates on 13 of the 19 paths. It happened to find optimal routes in these tests, but nothing guarantees it.

![Search performance](figures/03_search_performance.png)

## 2. Security tour: local search

Security must visit 5 locations (Main Gate, Library, CS, Engineering, Sports) and return to the gate. **2-opt hill climbing** improves a bad starting tour from 1,345 m to 945 m, and **random-restart hill climbing** reached 945 m in all 5 restarts. Checking all 12 possible tours confirms that **945 m is the global optimum**.

![Hill climbing](figures/05_hill_climbing.png)

## 3. Exam timetabling: constraint satisfaction

7 exams, 3 timeslots, 9 student-conflict constraints and 3 room/staff availability constraints.

![Constraint graph](figures/06_csp_constraint_graph.png)

| Solver | Assignments tried | Backtracks |
|---|---:|---:|
| Plain backtracking (worst order) | 47 | 11 |
| + MRV | 7 | 0 |
| + MRV, Degree, LCV | 7 | 0 |
| + MRV, Degree, LCV, Forward Checking | 7 | 0 |

The **minimum-remaining-values (MRV)** heuristic alone removes every dead end on this problem, cutting the work by 85%. With only **2 timeslots** the problem is impossible: AI, Data Structures and Machine Learning all conflict with each other, so they need 3 different slots.

![Timetable](figures/08_exam_timetable.png)

## What-if analysis

The notebook ends with 8 scenarios that change the problem and check how the solutions react: a more expensive or removed path, a new destination, a weaker heuristic, fewer timeslots, a new constraint, predicting MRV's first choice, and switching off forward checking.

## Acknowledgement

Course instructor: Dr. Fayçal Hamdi, Faculty of Computer and Information Systems, Islamic University of Madinah.

## Author of this repository

**Mohamed Lamarana Jalloh**, Public Health & Data Analyst
[Portfolio](https://jalloh-m-l-portfolio.web.app) · [LinkedIn](https://www.linkedin.com/in/jalloh-mohamed-l-97b1bb1a6/) · [Email](mailto:jallohmohamedlamarana3@gmail.com)

## Source code

The full source code is in a private repository. If you are a recruiter, lecturer or reviewer and would like to see it, email [jallohmohamedlamarana3@gmail.com](mailto:jallohmohamedlamarana3@gmail.com) and I will share it with you.

## Copyright

© 2026 the authors listed above. All rights reserved. See [LICENSE](LICENSE).
