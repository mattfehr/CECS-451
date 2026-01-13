import math
import heapq
import networkx as nx
from collections import defaultdict
from itertools import permutations

inadmissible_heuristic_count = 0

def parse_map(path: str) -> dict:
    adj = defaultdict(list)
    with open(path, "r") as file:
        for line in file:
            src, others = line.strip().split("-")
            for neighbor in others.split(","):
                dst, dist = neighbor.split("(")
                dist = float(dist.strip(")"))
                adj[src].append((dst, dist))  # directed only
    return adj

def parse_coordinates(path: str) -> dict:
    coords = {}
    with open(path, "r") as file:
        for line in file:
            name, latlong = line.strip().split(":")
            lat, lon = map(float, latlong.strip("()").split(","))
            coords[name] = (lat, lon)
    return coords

def haversine(city1, city2, coords):
    R = 3958.8
    lat1, lon1 = coords[city1]
    lat2, lon2 = coords[city2]
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    d = 2 * R * math.asin(math.sqrt(
        math.sin((lat2 - lat1) / 2) ** 2 +
        math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    ))
    return d # scaled down for admissibility

def heuristic(u, v):
    h = haversine(u, v, coords)
    for neighbor, weight in adj[u]:
        if neighbor == v and h > weight + 1e-6:
            print(f"⚠️  Heuristic overestimates: haversine({u} → {v}) = {h:.2f} > direct = {weight:.2f}")
            global inadmissible_heuristic_count
            inadmissible_heuristic_count += 1
    return h

def custom_dijkstra(src, dst, adj):
    distances = defaultdict(lambda: float("inf"))
    distances[src] = 0
    prev = {src: None}
    heap = [(0, src)]
    visited = set()

    while heap:
        curr_dist, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)

        if node == dst:
            break

        for neighbor, weight in adj[node]:
            if neighbor in visited:
                continue
            new_dist = curr_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                prev[neighbor] = node
                heapq.heappush(heap, (new_dist, neighbor))

    if dst not in prev:
        return None, float("inf")

    path = []
    node = dst
    while node:
        path.append(node)
        node = prev[node]
    return path[::-1], distances[dst]

def custom_astar(src, dst, adj, coords):
    g_costs = defaultdict(lambda: float("inf"))
    g_costs[src] = 0
    f_costs = {src: heuristic(src, dst)}
    came_from = {src: None}

    while f_costs:
        node = min(f_costs, key=f_costs.get)
        if node == dst:
            break

        for neighbor, distance in adj[node]:
            maybe_g = g_costs[node] + distance
            if maybe_g < g_costs[neighbor]:
                g_costs[neighbor] = maybe_g
                f_costs[neighbor] = maybe_g + heuristic(neighbor, dst)
                came_from[neighbor] = node

        del f_costs[node]
    else:
        return None, float("inf")

    path = []
    while node:
        path.append(node)
        node = came_from[node]
    return path[::-1], g_costs[dst]

if __name__ == "__main__":
    coords = parse_coordinates("coordinates.txt")
    adj = parse_map("map.txt")
    cities = list(coords.keys())

    G = nx.DiGraph()
    for src in adj:
        for dst, weight in adj[src]:
            G.add_edge(src, dst, weight=weight)

    failures_dijkstra = 0
    failures_astar = 0
    failures_my_astar = 0
    checked = 0

    for src, dst in permutations(cities, 2):
        checked += 1

        # --- Custom Dijkstra ---
        my_d_path, my_d_dist = custom_dijkstra(src, dst, adj)

        # --- NetworkX Dijkstra ---
        try:
            nx_d_path = nx.dijkstra_path(G, src, dst, weight='weight')
            nx_d_dist = nx.dijkstra_path_length(G, src, dst, weight='weight')
        except nx.NetworkXNoPath:
            nx_d_path, nx_d_dist = None, float("inf")

        # --- NetworkX A* ---
        try:
            nx_a_path = nx.astar_path(G, src, dst, heuristic=heuristic, weight='weight')
            nx_a_dist = nx.astar_path_length(G, src, dst, heuristic=heuristic, weight='weight')
        except nx.NetworkXNoPath:
            nx_a_path, nx_a_dist = None, float("inf")

        # --- Your A* ---
        my_a_path, my_a_dist = custom_astar(src, dst, adj, coords)

        # --- Compare existence ---
        if (my_d_path is None) != (nx_d_path is None):
            failures_dijkstra += 1
            print(f"❌ Path existence mismatch (custom Dijkstra vs NetworkX) {src} → {dst}")
            continue
        if (nx_d_path is None) != (nx_a_path is None):
            failures_astar += 1
            print(f"❌ Path existence mismatch (A* vs Dijkstra) {src} → {dst}")
            continue
        if (nx_d_path is None) != (my_a_path is None):
            failures_my_astar += 1
            print(f"❌ Path existence mismatch (Your A* vs Dijkstra) {src} → {dst}")
            continue

        # --- Compare distances/paths ---
        if abs(my_d_dist - nx_d_dist) > 1e-3 or my_d_path != nx_d_path:
            failures_dijkstra += 1
            print(f"❌ Mismatch (Your Dijkstra vs NetworkX) {src} → {dst}")
            print(f"  Yours     : {my_d_path} ({my_d_dist:.2f} mi)")
            print(f"  NetworkX  : {nx_d_path} ({nx_d_dist:.2f} mi)\n")

        if abs(nx_d_dist - nx_a_dist) > 1e-3 or nx_d_path != nx_a_path:
            failures_astar += 1
            print(f"❌ Mismatch (A* vs Dijkstra) {src} → {dst}")
            print(f"  Dijkstra  : {nx_d_path} ({nx_d_dist:.2f} mi)")
            print(f"  A*        : {nx_a_path} ({nx_a_dist:.2f} mi)\n")

        if abs(nx_d_dist - my_a_dist) > 1e-3 or nx_d_path != my_a_path:
            failures_my_astar += 1
            print(f"❌ Mismatch (Your A* vs Dijkstra) {src} → {dst}")
            print(f"  Dijkstra  : {nx_d_path} ({nx_d_dist:.2f} mi)")
            print(f"  Your A*   : {my_a_path} ({my_a_dist:.2f} mi)\n")

    print("======== Summary ========")
    print(f"Total directed pairs checked     : {checked}")
    print(f"Custom Dijkstra mismatches       : {failures_dijkstra}")
    print(f"NetworkX A* mismatches           : {failures_astar}")
    print(f"Your A* mismatches (vs Dijkstra) : {failures_my_astar}")
    print(f"Accuracy                         : {(checked - max(failures_dijkstra, failures_astar, failures_my_astar)) / checked * 100:.2f}%")
    print(f"Inadmissible heuristics found    : {inadmissible_heuristic_count}")
