import argparse
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from threading import local

Graph = dict[int, set[int]]


def build_graph(connections: Graph) -> Graph:
    graph = deepcopy(connections)
    for c in connections.keys():
        connected_to = connections[c]
        for x in connected_to:
            if x not in graph:
                graph[x] = set()
            graph[x].add(c)
    return graph


def solve(connections: Graph):
    graph = build_graph(connections)

    found = False
    while not found:
        # Remove the nodes with the least amount of connections
        lengths = list(map(lambda x: (x[0], len(x[1])), graph.items()))
        smallest = min(lengths, key=lambda x: x[1])[1]
        nodes_to_remove = [node[0] for node in lengths if node[1] == smallest]

        # Each iteration we remove the ones with the least connections (those are around the edges)
        for node in nodes_to_remove:
            old_links = graph.pop(node)
            for link in old_links:
                graph[link].remove(node)

        # If there is only 1 node, that is our middle node
        if len(lengths) == 1:
            return lengths[0]



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true", help="Use your puzzle input")
    args = parser.parse_args()

    filename = "input.in" if args.real else "input.sample"
    lines = Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    split_pairs = [line.split("-") for line in lines]
    connections: Graph = {
        int(pair[0]): set(map(int, pair[1].split(","))) for pair in split_pairs
    }

    print(solve(connections))
