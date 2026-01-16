"""
Route finding using Dijkstra's algorithm
"""
import heapq
import difflib
from railway_network import RailwayGraph

class RouteFinder:
    """
    Find optimal routes using Dijkstra's algorithm
    
    Time Complexity: O((V + E) log V) with priority queue
    """
    
    def __init__(self, graph):
        """
        Initialize route finder with graph
        
        Args:
            graph: RailwayGraph object
        """
        self.graph = graph
    
    def find_shortest_path(self, start_station, end_station):
        """
        Find shortest path using Dijkstra's algorithm
        
        Time: O((V + E) log V)
        Space: O(V)
        
        Args:
            start_station: departure station name
            end_station: destination station name
        
        Returns:
            (path_list, total_weight) or (None, None) if there are no paths
        """
        # check if stations exist to avoid erros
        if not self.graph.has_station(start_station) or not self.graph.has_station(end_station):
            return None, None
        
        # initialize trackers
        distances, previous, visited, priority_queue = self._initialize_dijkstra(start_station)

        # explore paths
        while priority_queue:
            # pop station with shortest distance so far (u=edge)
            current_distance, u = heapq.heappop(priority_queue)

            # stop early if reached destionation
            if u == end_station:
                break

            # if the station is already visited, skip
            if u in visited:
                continue

            # mark the current station as visited
            visited.add(u)

            # check all neighbors of the current station
            for v, weight in self.graph.get_neighbors(u):
                if v in visited:
                    continue
                
                # calculate the potential new distance from this neighbor
                new_distance = current_distance + weight

                # if new path is better than before:
                if new_distance < distances[v]:
                    distances[v] = new_distance
                    previous[v] = u  # record that  reached v via u
                    
                    # add this neighbor to the queue to explore its neighbors
                    heapq.heappush(priority_queue, (new_distance, v))

        # reconstruct the path and return results
        path = self._reconstruct_path(previous, start_station, end_station)

        # if the distance is still infinity no path has been found
        total_weight = distances[end_station]
        if total_weight == float('inf'):
            return None, None
            
        return path, total_weight

    
    def _initialize_dijkstra(self, start_station):
        """
        Set up the data structures needed to track distances and paths.

        Args:
            start_station: Starting station name
        
        Returns:
            distances, previous, visited, priority_queue
        """
        # infinite initially
        distances = {station: float('inf') for station in self.graph.get_all_stations()}

        # distance to the statrting station is 0
        distances[start_station] = 0

        # keep track of which station was used to get to the current one
        previous = {station: None for station in self.graph.get_all_stations()}

        # use set to make sure to use unique stations
        visited = set()

        # priority queue for nect station wih smallest distance
        priority_queue = [(0, start_station)]

        return distances, previous, visited, priority_queue

    
    def _reconstruct_path(self, previous, start, end):
        """
        Reconstruct path from previous nodes
        
        Args:
            previous: Dictionary mapping each station to its predecessor
            start: Starting station name
            end: Destination station name
        
        Returns:
            List of station names from start to end
        """
        path = []
        current = end

        # loop backward through previous dict
        while current is not None:
            path.append(current)
            # move to the station that came before this one
            current = previous[current]

        # reverse to get [start, ...., destinatio]
        # because starting was from [destination, ..., start]
        path.reverse()

        # if the first station in the path wasn't the start then the destination was unrecheable
        if path and path[0] == start:
            return path
        else:
            return []

    
    def _calculate_total_weight(self, path):
        """
        Calculate total weight (cost or time) along a path.
        
        Args:
            path: List of station names representing the route
        
        Returns:
            Total weight as a float
        """
        if not path or len(path) < 2:
            return 0

        total = 0.0

        # look at stations in pairs --> (path[i], path[i+1])
        # e.g. if path is [a, b, c], pairs are (a, b) and (b, c)
        for i in range(len(path) - 1):
            current_station = path[i]
            next_station = path[i+1]

            # get the neighbors of the the current station from the graph
            neighbors = self.graph.get_neighbors(current_station)

            # find the weight to track to the nect station
            for neighbor_name, weight in neighbors:
                    if neighbor_name == next_station:
                        total += weight
                        break # found the connection --> move to the next pair
                    
        return total



class RouteValidator:
    """
    Validates station names and routes
    """
    
    def __init__(self, graph):
        """Initialize with graph"""
        self.graph = graph
    
    def validate_station(self, station_name):
        """
        Check if single station exists in network
        
        Returns:
            (is_valid, error_message)
        """
        if self.graph.has_station(station_name):
            return True, ""
        return False, f"Error: Station '{station_name}' does not exist."
    

    def get_closest_match(self, station_name):
        """
        Fuzzy matching for station names
        
        Args:
            station_name: Station name to match
        
        Returns:
            Closest matching station name or None if no match found
        """
        # check for exact match first
        is_exact, _ = self.validate_station(station_name)
        if is_exact:
            return station_name

        all_stations = self.graph.get_all_stations()
        # n=1 returns the single best match, cutoff=0.6 is for typos
        matches = difflib.get_close_matches(station_name, all_stations, n=1, cutoff=0.6)
        return matches[0] if matches else None
    
    def validate_route(self, start, end):
        """
        Checks if both stations exist and aren't the same.
        
        Args:
            start: Departure station name
            end: Destination station name
        
        Returns:
            (is_valid, error_message, matched_start, matched_end)
        """
        # check if same
        if start.strip().lower() == end.strip().lower():
            return False, "Error: Departure and destination are the same.", None, None
        
        # match start station
        matched_start = self.get_closest_match(start)
        if not matched_start:
            return False, f"Error: Station '{start}' not recognized.", None, None
        
        # match end station
        matched_end = self.get_closest_match(end)
        if not matched_end:
            return False, f"Error: Station '{end}' not recognized.", None, None

        return True, "", matched_start, matched_end