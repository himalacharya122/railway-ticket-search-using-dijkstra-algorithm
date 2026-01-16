"""
Railway network graph implementation and data loading
"""
class Station:
    """
    Railway station class
    """
    
    def __init__(self, name):
        """Initialize station with name"""
        self.name = name
    
    def __hash__(self):
        """Make station hashable to use in dictionary"""
        # it will allow to use station objects as keys in self.graph = {} when finding routes
        return hash(self.name)
    
    def __eq__(self, other):
        """
        Check equality based on name.
        """
        # check if other is also a station object
        if isinstance(other, Station):
            return self.name == other.name
        
        # compare station object directly to a string, 
        # station_obj == "London"
        if isinstance(other, str):
            return self.name == other
            
        return False
    

class RailwayGraph:
    """
    Graph of railway network
    Uses adjacency list stored in dict
    
    Time Complexity: O(V + E)
    Space Complexity: O(V + E)
    """
    
    def __init__(self):
        """
        Initialize empty graph
        Graph structure: {station: [(neighbor, weight)...]}
        """
        self.graph = {}  # hash map for O(1) search
        self.stations = set()  # all unique stations
    
    def add_station(self, station_name):
        """
        Add a station to the network
        
        Args:
            station_name: Name of the station to add
        """
        # add station to graph if doens't exist
        # only add the station if its already not a key in the dict
        if station_name not in self.graph:
            # initialize station to hold tuples (neighbor, weight)
            self.graph[station_name] = []

            # keep it in set for faster lookup
            self.stations.add(station_name)
    
    def add_connection(self, station1, station2, weight):
        """
        Add bi-directional connection between two stations
       
        Args:
            station1: first station name
            station2: second station name
            weight: cost or time
        """
        # add the station first that doesn't exist ye
        # make sure both stations are in graph
        self.add_station(station1)
        self.add_station(station2)

        # convert weight to float for mathematical operations
        w = float(weight)

        # add connection from station1 to station2
        self.graph[station1].append((station2, w))

        # add reverse connection to go both ways
        self.graph[station2].append((station1, w))

    
    def get_neighbors(self, station):
        """
        Get all neighbor stations

        Args:
            station: Station name
        
        Returns:
            List of (neighbor_station, weight)
        """
        # if station is not in the graph --> return empty list
        return self.graph.get(station, [])
    
    def has_station(self, station_name):
        """
        Check if station exists in network
        Validate user input before starting a search
        
        Args:
            station_name: Name of station to check
        
        Returns:
            True if station exists, False otherwise
        """
        # use set for faster search
        return station_name in self.stations
    
    def get_all_stations(self):
        """
        Get list of all station names
        """
        # convert the set into list for easy sorting
        return list(self.stations)


class NetworkLoader:
    """
    Load railway network from the file
    """
    
    def __init__(self):
        self.cost_graph = RailwayGraph()
        self.time_graph = RailwayGraph()
    
    def load_from_csv(self, filepath):
        """
        Load network data from CSV file
        
        Args:
            filepath: Path to CSV file containing network data
        """
        # use with to make sure the file closes automatically even if there's an error
        with open(filepath, 'r') as file:
            for line in file:
                # skip empty lines
                if not line.strip():
                    continue
                
                # parse the data
                str1, str2, cost, time = self._parse_csv(line)
                
                # add the connection to the cost graph using the cost value
                self.cost_graph.add_connection(str1, str2, cost)
                
                # ddd the connection to the time graph using the time value
                self.time_graph.add_connection(str1, str2, time)
    
    def _parse_csv(self, line):
        """
        take a raw string from file and return cleaned data --> ("bristol","london", 10.0, 15.0)

        Args:
            line: Raw CSV line string
        
        Returns:
            (station1, station2, cost, time) tuple
        """
        # split string
        parts = line.split(',')

        # remove extra spaces and newline
        # covert numbers to float to do operations
        str1 = parts[0].strip()
        str2 = parts[1].strip()
        cost = float(parts[2].strip())
        time = float(parts[3].strip())

        return str1, str2, cost, time

    def get_cost_graph(self):
        """
        Get the cost-weighted graph
        
        Returns:
            RailwayGraph weighted by cost
        """
        return self.cost_graph
    
    def get_time_graph(self):
        """
        Get the time-weighted graph
        
        Returns:
            RailwayGraph weighted by time
        """
        return self.time_graph