import argparse
from collections import defaultdict
import heapq
import sys

def parse_map(path: str) -> dict:
    adj_list = defaultdict(list)
    with open(path, "r") as file:
        for line in file:
            src, others = line.split("-")
            for neighbor in others.strip().split(","):
                dst, dist = neighbor.split("(")
                dist = float(dist.strip()[:-1])
                adj_list[src].append((dst, dist))
                #adj_list[dst].append((src, dist))  # undirected
    return adj_list

def parse_coordinates(path: str) -> dict:
    coords = {}
    with open(path, "r") as file:
        for line in file:
            name, latlong = line.strip().split(":")
            lat, lon = map(float, latlong.strip("()").split(","))
            coords[name] = (lat, lon)
    return coords

if __name__ == "__main__":
    # Load graph and coordinates
    coords = parse_coordinates("coordinates.txt")
    adj_list = parse_map("map.txt")

    # Parse command line args
    parser = argparse.ArgumentParser(description="Run Dijkstra's algorithm between two cities.")
    parser.add_argument("source", help="Starting city")
    parser.add_argument("destination", help="Ending city")
    args = parser.parse_args()

    src, dst = args.source, args.destination

    # Validate cities
    if src not in coords or dst not in coords:
        print("Invalid city name(s)")
        sys.exit(1)

    # Dijkstra’s algorithm setup
    distances = defaultdict(lambda: float("inf"))
    distances[src] = 0
    came_from = {src: None}
    visited = set()
    heap = [(0, src)]

    while heap:
        curr_dist, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)

        if node == dst:
            break

        for neighbor, weight in adj_list[node]:
            new_dist = curr_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                came_from[neighbor] = node
                heapq.heappush(heap, (new_dist, neighbor))

    # Reconstruct path
    if dst not in came_from:
        print("No path found.")
        sys.exit(1)

    path = []
    curr = dst
    while curr:
        path.append(curr)
        curr = came_from[curr]
    path.reverse()

    print(f"From city: {src}")
    print(f"To city: {dst}")
    print(f"Best route: {' - '.join(path)}")
    print(f"Total distance: {distances[dst]:.2f} miles")
