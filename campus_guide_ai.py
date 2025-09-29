import json
from datetime import datetime
from typing import Dict, List, Tuple, Optional

class CampusGuideAI:
    def __init__(self):
        self.campus_data = {
            "buildings": {
                "BLDG-01": {"name": "Main Administration", "dept": "Admissions, Registrar"},
                "BLDG-07": {"name": "Watson Hall", "dept": "Lecture Halls"},
                "BLDG-15": {"name": "Physics Building", "dept": "Physics Department"},
                "BLDG-22": {"name": "Gym", "dept": "Athletics"},
                "BLDG-30": {"name": "Dormitory", "dept": "Student Housing"}
            },
            "paths": {
                ("BLDG-22", "BLDG-07"): {"time": 7, "distance": 400, "covered": False},
                ("BLDG-30", "BLDG-01"): {"time": 8, "distance": 500, "covered": False},
                ("BLDG-30", "BLDG-01", "tunnel"): {"time": 11, "distance": 600, "covered": True, "accessible": True}
            },
            "weather": "rainy",
            "current_time": "08:45"
        }
    
    def analyze_goal(self, query: str) -> Dict:
        """Extract explicit and implicit goals from user query"""
        query_lower = query.lower()
        
        # Extract destination
        destination = None
        for code, info in self.campus_data["buildings"].items():
            if info["name"].lower() in query_lower or code.lower() in query_lower:
                destination = code
                break
        
        # Extract constraints and preferences
        constraints = {
            "time_critical": any(word in query_lower for word in ["minutes", "hurry", "quick", "fast"]),
            "accessibility_needed": any(word in query_lower for word in ["suitcase", "wheelchair", "accessible"]),
            "weather_sensitive": "rain" in query_lower or self.campus_data["weather"] == "rainy"
        }
        
        return {"destination": destination, "constraints": constraints}
    
    def calculate_utility(self, path_options: List[Dict]) -> Dict:
        """Score paths based on weighted criteria"""
        best_path = None
        best_score = -1
        
        for path in path_options:
            score = 0
            # Time efficiency (high weight)
            score += (20 - path["time"]) * 3
            # Comfort/weather (variable weight)
            if path.get("covered") and self.campus_data["weather"] == "rainy":
                score += 15
            # Accessibility (critical if needed)
            if path.get("accessible"):
                score += 10
            
            if score > best_score:
                best_score = score
                best_path = path
        
        return best_path
    
    def generate_response(self, query: str, current_location: str) -> str:
        """Generate complete navigation response"""
        goal_analysis = self.analyze_goal(query)
        destination = goal_analysis["destination"]
        constraints = goal_analysis["constraints"]
        
        if not destination:
            return "I couldn't identify your destination. Could you specify which building you need to reach?"
        
        # Get path options
        path_options = []
        for path_key, path_info in self.campus_data["paths"].items():
            if path_key[0] == current_location and path_key[1] == destination:
                path_options.append({**path_info, "route_type": path_key[2] if len(path_key) > 2 else "direct"})
        
        if not path_options:
            return f"No route found from {current_location} to {destination}."
        
        best_path = self.calculate_utility(path_options)
        dest_name = self.campus_data["buildings"][destination]["name"]
        
        # Format response
        response = f"**Goal Confirmation:** Getting you to {dest_name} ({destination}).\n\n"
        
        route_name = "Covered Route" if best_path.get("covered") else "Direct Route"
        reason = "to keep you dry" if best_path.get("covered") and constraints["weather_sensitive"] else "for speed"
        response += f"**Recommended Route:** {route_name} ({reason}).\n\n"
        
        response += f"**Instructions:** {best_path['time']}-minute walk via the main path.\n\n"
        
        # Proactive tips
        if constraints["weather_sensitive"] and not best_path.get("covered"):
            response += "**Tip:** Bring an umbrella - this route is mostly outdoors.\n\n"
        
        response += "Would you like directions to your next destination?"
        
        return response

# Example usage
def main():
    agent = CampusGuideAI()
    
    # Test scenarios
    print("=== Campus Navigation AI Demo ===\n")
    
    query1 = "I have a class in Watson Hall in 10 minutes. I'm at the gym."
    print("Query:", query1)
    print("Response:", agent.generate_response(query1, "BLDG-22"))
    print("\n" + "="*50 + "\n")
    
    query2 = "What's the best way to get to the Admissions Office? It's raining, and I have a suitcase."
    print("Query:", query2)
    print("Response:", agent.generate_response(query2, "BLDG-30"))

if __name__ == "__main__":
    main()