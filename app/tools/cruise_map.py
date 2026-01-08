"""
Cruise map tool for visualizing cruise routes on a map.

Uses port coordinates to generate interactive maps showing
departure ports, destinations, and routes.
"""

from typing import Dict, Any, List, Tuple, Optional
import re
from app.tools.base import BaseTool, ToolSchema, ToolParameter
from app.agent.ollama_adapter import OllamaAdapter
from app.utils.logging import setup_logging

logger = setup_logging(__name__)


# Port coordinates database (lat, lon)
PORT_COORDINATES = {
    # Florida
    "Miami, FL": (25.7617, -80.1918),
    "Miami": (25.7617, -80.1918),
    "Fort Lauderdale, FL": (26.1224, -80.1373),
    "Fort Lauderdale": (26.1224, -80.1373),
    "Port Canaveral, FL": (28.4091, -80.6076),
    "Port Canaveral": (28.4091, -80.6076),
    "Tampa, FL": (27.9506, -82.4572),
    "Tampa": (27.9506, -82.4572),
    "Jacksonville, FL": (30.3322, -81.6557),
    
    # Texas
    "Galveston, TX": (29.3013, -94.7977),
    "Galveston": (29.3013, -94.7977),
    
    # California
    "Los Angeles, CA": (33.7701, -118.1937),
    "Long Beach (Los Angeles), CA": (33.7701, -118.1937),
    "Long Beach": (33.7701, -118.1937),
    "San Diego, CA": (32.7157, -117.1611),
    "San Diego": (32.7157, -117.1611),
    "San Francisco, CA": (37.8080, -122.4177),
    "San Francisco": (37.8080, -122.4177),
    
    # Other US Ports
    "New York, NY": (40.7128, -74.0060),
    "Boston, MA": (42.3601, -71.0589),
    "Seattle, WA": (47.6062, -122.3321),
    "Baltimore, MD": (39.2904, -76.6122),
    "Charleston, SC": (32.7765, -79.9311),
    "New Orleans, LA": (29.9511, -90.0715),
    "Norfolk, VA": (36.8508, -76.2859),
    "Honolulu, HI": (21.3099, -157.8581),
    
    # Caribbean
    "Nassau": (25.0443, -77.3504),
    "Nassau, Bahamas": (25.0443, -77.3504),
    "Grand Cayman": (19.3133, -81.2546),
    "Jamaica": (18.1096, -77.2975),
    "Cozumel": (20.5083, -86.9458),
    "Cozumel, Mexico": (20.5083, -86.9458),
    "St. Thomas": (18.3381, -64.8941),
    "St. Maarten": (18.0425, -63.0548),
    "Aruba": (12.5211, -69.9683),
    "Curacao": (12.1696, -68.9900),
    "Curaçao": (12.1696, -68.9900),
    "Bonaire": (12.2019, -68.2624),
    "Barbados": (13.1939, -59.5432),
    "San Juan": (18.4655, -66.1057),
    "San Juan, Puerto Rico": (18.4655, -66.1057),
    "Roatán": (16.3369, -86.5397),
    "Belize": (17.4987, -88.1901),
    "Antigua": (17.0608, -61.7964),
    "St. Kitts": (17.3578, -62.7830),
    "St. Lucia": (14.0101, -60.9870),
    "St. Vincent": (13.2528, -61.1971),
    "St. Vincent and the Grenadines": (13.2528, -61.1971),
    "Dominica": (15.4150, -61.3710),
    "Grenada": (12.0561, -61.7488),
    "Tobago": (11.2500, -60.7333),
    "Trinidad": (10.6918, -61.2225),
    "Trinidad and Tobago": (10.6918, -61.2225),
    "Tortola": (18.4207, -64.6399),
    "Catalina Island (private)": (24.6285, -76.8395),
    "St. John": (18.3358, -64.7261),
    
    # Mexico
    "Puerto Vallarta": (20.6534, -105.2253),
    "Cabo San Lucas": (22.8905, -109.9167),
    "Mazatlán": (23.2494, -106.4111),
    "Manzanillo": (19.0519, -104.3336),
    "Ensenada": (31.8667, -116.6000),
    "Progreso": (21.2817, -89.6650),
    "Progreso, Mexico": (21.2817, -89.6650),
    
    # Alaska
    "Juneau": (58.3019, -134.4197),
    "Ketchikan": (55.3422, -131.6461),
    "Skagway": (59.4584, -135.3138),
    "Sitka": (57.0531, -135.3300),
    "Glacier Bay": (58.6658, -136.9001),
    
    # Hawaii
    "Maui": (20.7984, -156.3319),
    "Kauai": (22.0964, -159.5261),
    "Kona": (19.6390, -155.9969),
    
    # Canada
    "Vancouver, BC": (49.2827, -123.1207),
    "Victoria, BC": (48.4284, -123.3656),
    
    # Bermuda
    "Bermuda": (32.3078, -64.7505),
}


class CruiseMapTool(BaseTool):
    """
    Tool for generating interactive cruise route maps.
    
    Visualizes cruise routes with departure ports, destinations,
    and travel paths on an interactive map.
    """
    
    @property
    def name(self) -> str:
        return "cruise_map"
    
    @property
    def description(self) -> str:
        return "Generates an interactive map showing cruise routes with departure port and destination ports."
    
    def get_schema(self) -> ToolSchema:
        """
        Define cruise map parameter schema.
        
        Returns:
            Schema with ports parameter
        """
        return ToolSchema(
            name=self.name,
            description=self.description,
            parameters=[
                ToolParameter(
                    name="departure_port",
                    type="string",
                    description="Departure port name (e.g., 'Miami, FL')",
                    required=True
                ),
                ToolParameter(
                    name="destination_ports",
                    type="string",
                    description="Comma-separated list of destination ports (e.g., 'Grand Cayman, Jamaica, Cozumel')",
                    required=True
                )
            ]
        )
    
    def _get_coordinates_from_llm(self, port_name: str, context: str = "") -> Optional[Tuple[float, float]]:
        """
        Use LLM to get coordinates for a port/city that's not in the database.
        
        Args:
            port_name: Port or city name
            context: Additional context like country or region
            
        Returns:
            (latitude, longitude) tuple or None if not found
        """
        try:
            logger.info(f"Asking LLM for coordinates of '{port_name}'")
            
            ollama = OllamaAdapter()
            
            # Enhance the query with context about cruise ports
            query = f"the cruise port {port_name}"
            if context:
                query = f"{port_name} in {context}"
            
            prompt = f"""What are the exact latitude and longitude coordinates for {query}?

IMPORTANT: If the location name could be ambiguous, choose the most common cruise port destination.

Provide ONLY the coordinates in this exact format:
Latitude: [number]
Longitude: [number]

Do not include any other text or explanation."""
            
            response = ollama.generate(prompt, stream=False)
            
            # Parse the response to extract coordinates
            lat_match = re.search(r'Latitude:\s*(-?\d+\.\d+)', response, re.IGNORECASE)
            lon_match = re.search(r'Longitude:\s*(-?\d+\.\d+)', response, re.IGNORECASE)
            
            if lat_match and lon_match:
                latitude = float(lat_match.group(1))
                longitude = float(lon_match.group(1))
                logger.info(f"LLM provided coordinates for '{port_name}': ({latitude}, {longitude})")
                return (latitude, longitude)
            else:
                logger.warning(f"Could not parse LLM response for coordinates: {response}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting coordinates from LLM: {str(e)}")
            return None
    
    def _get_coordinates(self, port_name: str) -> Optional[Tuple[float, float]]:
        """
        Get coordinates for a port name.
        First tries the database, then falls back to LLM if not found.
        
        Args:
            port_name: Port name to look up
            
        Returns:
            (latitude, longitude) tuple or None if not found
        """
        # Try exact match first
        port_name = port_name.strip()
        if port_name in PORT_COORDINATES:
            return PORT_COORDINATES[port_name]
        
        # Try case-insensitive match
        for key, coords in PORT_COORDINATES.items():
            if key.lower() == port_name.lower():
                return coords
        
        # Try partial match
        for key, coords in PORT_COORDINATES.items():
            if port_name.lower() in key.lower() or key.lower() in port_name.lower():
                return coords
        
        # If not found in database, try LLM with enhanced context
        logger.info(f"Port '{port_name}' not in database, querying LLM for coordinates")
        
        # Extract country/region context from port name if present
        context = ""
        # Check if port name already includes country/region (e.g., "City, Country")
        if ',' in port_name:
            parts = port_name.split(',')
            if len(parts) >= 2:
                # Already has country/region info
                context = ""
        else:
            # For ports without country info, try to infer from common patterns
            # or default to asking about cruise port context
            context = ""
        
        return self._get_coordinates_from_llm(port_name, context)
    
    def execute(self, departure_port: str, destination_ports: str) -> Dict[str, Any]:
        """
        Generate cruise route map data.
        
        Args:
            departure_port: Departure port name
            destination_ports: Comma-separated destination ports
            
        Returns:
            Map data including ports, coordinates, and route
        """
        try:
            # Get departure port coordinates
            departure_coords = self._get_coordinates(departure_port)
            if not departure_coords:
                return {
                    "ok": False,
                    "tool": self.name,
                    "result": None,
                    "error": f"Could not find coordinates for departure port '{departure_port}'"
                }
            
            # Parse and get destination port coordinates
            dest_ports = [p.strip() for p in destination_ports.split(',')]
            ports_data = [
                {
                    "name": departure_port,
                    "coords": departure_coords,
                    "type": "departure"
                }
            ]
            
            route_coords = [departure_coords]
            
            for port in dest_ports:
                coords = self._get_coordinates(port)
                if coords:
                    ports_data.append({
                        "name": port,
                        "coords": coords,
                        "type": "destination"
                    })
                    route_coords.append(coords)
                else:
                    logger.warning(f"Port '{port}' not found in coordinates database")
            
            if len(ports_data) == 1:
                return {
                    "ok": False,
                    "tool": self.name,
                    "result": None,
                    "error": "No valid destination ports found"
                }
            
            # Calculate bounds for map zoom
            lats = [coords[0] for coords in route_coords]
            lons = [coords[1] for coords in route_coords]
            
            bounds = {
                "north": max(lats),
                "south": min(lats),
                "east": max(lons),
                "west": min(lons)
            }
            
            # Calculate center
            center = {
                "lat": (bounds["north"] + bounds["south"]) / 2,
                "lon": (bounds["east"] + bounds["west"]) / 2
            }
            
            result_data = {
                "ports": ports_data,
                "route": route_coords,
                "bounds": bounds,
                "center": center,
                "map_html_id": f"cruise_map_{hash(departure_port + destination_ports) % 10000}"
            }
            
            logger.info(f"Generated map for route: {departure_port} -> {', '.join(dest_ports)}")
            
            return {
                "ok": True,
                "tool": self.name,
                "result": result_data,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"Error generating cruise map: {str(e)}")
            return {
                "ok": False,
                "tool": self.name,
                "result": None,
                "error": str(e)
            }
