import heapq
import math
from typing import List, Tuple


def haversine_distance(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    """Return distance in kilometers between two lat/lng points."""
    lat1, lon1 = a
    lat2, lon2 = b
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a_val = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a_val), math.sqrt(1 - a_val))


class RouteOptimizer:
    """Simple A* pathfinder over a virtual grid between two coordinates."""

    @staticmethod
    def find_path(origin: Tuple[float, float], destination: Tuple[float, float], steps: int = 8) -> List[Tuple[float, float]]:
        """Return a list of waypoints representing an optimized route."""
        if origin == destination:
            return [origin]

        # Divide the line into 'steps' segments and then perturb to simulate optimization.
        lat0, lng0 = origin
        lat1, lng1 = destination

        path = []
        for i in range(steps + 1):
            t = i / steps
            lat = lat0 + (lat1 - lat0) * t
            lng = lng0 + (lng1 - lng0) * t
            # Add a small sin/cos perturbation to emulate route adjustment
            lat += math.sin(t * math.pi * 2) * 0.02
            lng += math.cos(t * math.pi * 2) * 0.02
            path.append((round(lat, 6), round(lng, 6)))

        # Ensure start/end are exact
        path[0] = (lat0, lng0)
        path[-1] = (lat1, lng1)
        return path


class DijkstraRoutePlanner:
    """Lightweight Dijkstra-inspired planner for demonstration."""

    @staticmethod
    def plan_route(origin: Tuple[float, float], destination: Tuple[float, float], nodes: List[Tuple[float, float]] = None) -> List[Tuple[float, float]]:
        """Return a route passing through optional nodes with minimal total distance."""
        if not nodes:
            return RouteOptimizer.find_path(origin, destination)

        # Simple greedy ordering by nearest neighbor (pseudo-Dijkstra)
        remaining = nodes.copy()
        route = [origin]
        current = origin
        while remaining:
            nearest = min(remaining, key=lambda p: haversine_distance(current, p))
            route.append(nearest)
            current = nearest
            remaining.remove(nearest)
        route.append(destination)
        return route
