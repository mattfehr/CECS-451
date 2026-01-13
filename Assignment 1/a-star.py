import argparse
from collections import defaultdict
import math
import sys

def parse_map(path : str) -> dict:
    """
    parse the map into a adjacency list graph
    """
    adj_list = defaultdict(list)
    with open(path, "r") as file:
        for line in file.readlines():
            src, other = line.split("-")
            destinations = other.split(",")
            for place in destinations:
                dst, distance = place.split("(")
                distance = distance.strip()                     #remove whitespace/newline
                distance = float(distance[:-1])
                adj_list[src].append((dst, distance))
                #adj_list[dst].append((src, distance))           #both directions for non directed graph
    return adj_list

def parse_coordinates(path : str) -> dict:
    """
    pasrse coordinates into a (location : [coordinates]) dictionary
    """
    coordinates = {}
    with open(path, "r") as file:
        for line in file.readlines():
            location, coords = line.split(":")
            lat, long = coords[1: len(coords)-2].split(",")
            coordinates[location] = (float(lat), float(long))
    return coordinates

def find_straight_distance(loc1 : str, loc2 : str) ->  float:
    """
    find straight line distance between two locations with Haversine forumala
    """
    R = 3958.8
    coordinates = coords[loc1] + coords[loc2]
    lat1, long1, lat2, long2 = map(lambda x: x * (math.pi/180), coordinates)

    d = 2 * R * math.asin(math.sqrt((math.sin((lat2-lat1)/2)**2) + math.cos(lat1) * math.cos(lat2) * (math.sin((long2-long1)/2)**2)))
    return d


if __name__ == "__main__":
    #parse both files
    coords = parse_coordinates("coordinates.txt")
    #print(coords)
    adj_list = parse_map("map.txt")
    #print(adj_list)

    #parse the arguments from the command line
    parser = argparse.ArgumentParser(description="Run A* search between two locations")
    parser.add_argument("source", help="Starting location name")
    parser.add_argument("destination", help="Ending location name")
    args = parser.parse_args()
    src = args.source
    dst = args.destination

    if src not in coords and dst not in coords:
        print(f"{src} and {dst} do not exist")
        sys.exit(1)
    elif src not in coords:
        print(f"{src} does not exist")
        sys.exit(1)
    elif dst not in coords:
        print(f"{dst} does not exist")
        sys.exit(1)
    
    #a*
    g_costs = defaultdict(lambda: float("inf"))             #best known cost so far to reach node
    f_costs = {}
    g_costs[src] = 0                                        
    f_costs[src] = find_straight_distance(src, dst)

    came_from = {src : None}        #dictionary used to track the path

    #keep going until all possible paths explored
    while f_costs:
        node = min(f_costs, key=f_costs.get)    #take the node with the smallest f_cost

        if node == dst:
            # print("done")
            break
        
        #look at all the neighbors of the current node
        for neighbor, distance in adj_list[node]:
            maybe_g = g_costs[node] + distance

            #only update if it's a new lowest cost
            if maybe_g < g_costs[neighbor]:                         #cant check by f-cost else the came from gets messed up
                g_costs[neighbor] = maybe_g
                h_cost = find_straight_distance(neighbor, dst)
                f_costs[neighbor] = maybe_g + h_cost
                came_from[neighbor] = node 

        del f_costs[node]  #make sure this node doesnt get selected again (no cheaper path to it can be discovered)
    else:
        print("No path")
        sys.exit()

    #reconstruct path
    path = []
    while node:
        path.append(node)
        node = came_from[node]
    route = " - ".join(path[::-1])

    print(f"From city: {src}")
    print(f"To city: {dst}")
    print(f"Best route: {route}")
    print(f"Total distance: {g_costs[dst]:.2f} miles")

    # print(g_costs)
    # print(f_costs)
    

    

            
