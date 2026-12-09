import argparse
import networkx as nx
from collections import deque
from copy import deepcopy
from pathlib import Path
from networkx import Graph

LocalGraph = dict[int, set[int]]


def build_graph(connections: LocalGraph) -> LocalGraph:
    graph = deepcopy(connections)
    for c in connections.keys():
        connected_to = connections[c]
        for x in connected_to:
            if x not in graph:
                graph[x] = set()
            graph[x].add(c)
    return graph


def get_coords_at_distance(point: tuple[int, int], d: int) -> set[tuple[int, int]]:
    coords = set()
    base_x, base_y = point
    for dx in range(-d, d + 1):
        dy = d - abs(dx)
        coords.add((base_x + dx, base_y + dy))
        coords.add((base_x + dx, base_y - dy))
    return coords


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


LIGHT_1 = (47, 30)
LIGHT_2 = (29, 59)
LIGHT_3 = (56, 35)


def solve(connections: LocalGraph):
    graph = build_graph(connections)
    G = Graph(graph)
    Q = deque()
    # Start with a basically random node connected to 1
    Q.append(list(graph[1])[0])
    D = {1: LIGHT_1, 2: LIGHT_2, 3: LIGHT_3}
    while 2026 not in D:
        light_id = Q.popleft()
        d1 = len(nx.shortest_path(G, source=1, target=light_id)) - 1
        d2 = len(nx.shortest_path(G, source=2, target=light_id)) - 1
        d3 = len(nx.shortest_path(G, source=3, target=light_id)) - 1

        anchor_distances = [(D[1], d1), (D[2], d2), (D[3], d3)]
        closest, distance = min(anchor_distances, key=lambda anchor: anchor[1])
        res = {
            point
            for point in get_coords_at_distance(closest, distance)
            if all(manhattan_distance(point, anchor) == d for anchor, d in anchor_distances)
        }
        if len(res) == 1:
            # We found the single coordinate
            D[light_id] = res.pop()
        else:
            seen = set()
            while len(res) > 1:
                # Get a node we know the coords of
                n = [k for k in D.keys() if k not in seen][0]
                d = len(nx.shortest_path(G, source=n, target=light_id)) - 1
                res = {point for point in res if manhattan_distance(point, D[n]) == d}
                seen.add(n)
            D[light_id] = res.pop()

        for neighbour in graph[light_id]:
            if neighbour not in D and neighbour not in Q:
                Q.append(neighbour)

    return D[2026]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    split_pairs = [line.split("-") for line in lines]
    connections: LocalGraph = {
        int(pair[0]): set(map(int, pair[1].split(","))) for pair in split_pairs
    }

    print(solve(connections))
