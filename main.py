"""
Train ticket search system - main application interface
"""
from railway_network import NetworkLoader
from route_finder import RouteFinder, RouteValidator
import sys


class TrainTicketSearch:
    def __init__(self):
        """Initialize the train ticket search system"""
        # initialize system
        self.loader = NetworkLoader()
        self.cost_finder = None
        self.time_finder = None
        self.validator = None
    
    def load_network(self, filepath):
        """
        Load railway network from CSV file
        
        Args:
            filepath: Path to the CSV data file
        """
        # load railway network
        try:
            self.loader.load_from_csv(filepath)
            
            # create the route finders
            self.cost_finder = RouteFinder(self.loader.get_cost_graph())
            self.time_finder = RouteFinder(self.loader.get_time_graph())
            
            # create a validator using one of the graphs
            self.validator = RouteValidator(self.loader.get_cost_graph())
            print(f"Successfully loaded network from {filepath}")
        except FileNotFoundError:
            print(f"Error: Could not find file at {filepath}")
    
    def search_route(self, start, end, preference):
        """
        Search for optimal route based on user preference
        
        Args:
            start: Departure station name
            end: Destination station name
            preference: Either 'cost' or 'time'
        
        Returns:
            (path, weight) tuple or (None, None) if no route found
        """
        # search for routes based on user preference

        # validate the input
        is_valid, error_msg, matched_start, matched_end = self.validator.validate_route(start, end)

        if not is_valid:
            print(error_msg)
            return None, None

        # pick the correct finder
        if preference == 'cost':
            return self.cost_finder.find_shortest_path(matched_start, matched_end)
        else:
            return self.time_finder.find_shortest_path(matched_start, matched_end)
    
    def display_route(self, path, preference):
        """
        Display route information to console
        
        Args:
            path: List of station names in the route
            preference: Either 'cost' or 'time' indicating optimization method
        """
        # display route information
        if not path:
            print("No route found between these stations.")
            return

        actual_cost = self.cost_finder._calculate_total_weight(path)
        actual_time = self.time_finder._calculate_total_weight(path)

        print(f"\nOptimal route found ({preference.capitalize()} optimized):")
        print(" -> ".join(path))
        print(f"Total Cost: £{actual_cost:.2f}")
        print(f"Total Time: {actual_time} Minutes")
        print(f"Total Stations: {len(path)}")
    
    def save_route_to_file(self, path, preference, filename):
        """
        Save route details to a text file
        
        Args:
            path: List of station names in the route
            preference: Either 'cost' or 'time' indicating optimization method
            filename: Output filename
        """
        # save route details
        try:
            actual_cost = self.cost_finder._calculate_total_weight(path)
            actual_time = self.time_finder._calculate_total_weight(path)
            
            with open(filename, 'w') as f:
                f.write(f"Journey Details ({preference.upper()} optimized)\n\n")
                f.write(f"Route: {' -> '.join(path)}\n\n")
                f.write(f"Total Cost: £{actual_cost:.2f} (Optimized)\n")
                f.write(f"Total Time: {actual_time} Minutes\n")
                f.write(f"Total Stations: {len(path)}\n")
        except Exception as e:
            print(f"Failed to save file: {e}")


# main function for orchestratioon
def main():
    """
    Main function to run the train ticket search system
    """
    print("Train Ticket Search System")
    system = TrainTicketSearch()
    
    try:
        system.load_network("dataset/task1_3_data.csv")
    except Exception:
        sys.exit(1)
    
    print("\nPlease enter details:")
    start_input = input("Departure station: ").strip()
    end_input = input("Destination station: ").strip()

    is_valid, error_msg, start_station, end_station = system.validator.validate_route(start_input, end_input)
    
    if not is_valid:
        print(error_msg)
        sys.exit(1)

    if start_input.lower() != start_station.lower() or end_input.lower() != end_station.lower():
        print(f"Interpreting search as: {start_station} to {end_station}")
    
    print("\nSearch options:")
    print("1. Find cheapest route")
    print("2. Find fastest route")
    print("3. Compare both options")
    choice = input("\nEnter (1, 2, or 3): ").strip()
    
    # logic to handle comparison
    if choice == '3':
        # search for both
        path_c, _ = system.search_route(start_station, end_station, 'cost')
        path_t, _ = system.search_route(start_station, end_station, 'time')
        
        # display both
        system.display_route(path_c, 'cost')
        system.display_route(path_t, 'time')
        
        # ask user which one to save
        save_choice = input("\nSave which route? (1 for Cheapest, 2 for Fastest, N for none): ").strip()
        if save_choice == '1':
            system.save_route_to_file(path_c, 'cost', f"route_{start_station}_to_{end_station}_cheapest.txt")
        elif save_choice == '2':
            system.save_route_to_file(path_t, 'time', f"route_{start_station}_to_{end_station}_fastest.txt")
            
    else:
        preference = 'cost' if choice == '1' else 'time'
        path, _ = system.search_route(start_station, end_station, preference)
        if path:
            system.display_route(path, preference)
            output_file = f"route_{start_station}_to_{end_station}_{preference}.txt"
            system.save_route_to_file(path, preference, output_file)
            print(f"\nRoute details saved to {output_file}")
        else:
            print("No route found.")

if __name__ == "__main__":
    main()