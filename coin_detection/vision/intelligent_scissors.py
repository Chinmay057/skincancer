"""
Intelligent Scissors - Live-wire algorithm for magnetic lasso tool
Uses Dijkstra's algorithm to find optimal path along edges
"""

import cv2
import numpy as np
import heapq
from collections import defaultdict


class IntelligentScissors:
    def __init__(self, cost_map):
        """
        Initialize intelligent scissors
        
        Args:
            cost_map: 2D array of edge costs (lower = better edge)
        """
        self.cost_map = cost_map
        self.height, self.width = cost_map.shape
        
        # Path cache for performance
        self.last_seed_point = None
        self.distance_map = None
        self.parent_map = None
    
    def compute_paths_from_seed(self, seed_x, seed_y, max_distance=None):
        """
        Compute shortest paths from seed point to all other points using Dijkstra
        
        Args:
            seed_x, seed_y: Starting point
            max_distance: Maximum distance to compute (None = entire image)
        
        Returns:
            tuple: (distance_map, parent_map)
        """
        # Initialize
        distance_map = np.full((self.height, self.width), np.inf, dtype=np.float32)
        parent_map = np.full((self.height, self.width, 2), -1, dtype=np.int32)
        visited = np.zeros((self.height, self.width), dtype=bool)
        
        # Priority queue: (distance, x, y)
        pq = [(0.0, seed_x, seed_y)]
        distance_map[seed_y, seed_x] = 0.0
        
        # 8-connectivity neighbors
        neighbors = [
            (-1, -1), (0, -1), (1, -1),
            (-1,  0),          (1,  0),
            (-1,  1), (0,  1), (1,  1)
        ]
        
        while pq:
            current_dist, x, y = heapq.heappop(pq)
            
            # Skip if already visited
            if visited[y, x]:
                continue
            
            visited[y, x] = True
            
            # Stop if max distance reached
            if max_distance and current_dist > max_distance:
                continue
            
            # Check all neighbors
            for dx, dy in neighbors:
                nx, ny = x + dx, y + dy
                
                # Check bounds
                if not (0 <= nx < self.width and 0 <= ny < self.height):
                    continue
                
                # Skip if already visited
                if visited[ny, nx]:
                    continue
                
                # Calculate edge cost
                edge_cost = self._calculate_edge_cost(x, y, nx, ny)
                new_dist = current_dist + edge_cost
                
                # Update if shorter path found
                if new_dist < distance_map[ny, nx]:
                    distance_map[ny, nx] = new_dist
                    parent_map[ny, nx, 0] = x
                    parent_map[ny, nx, 1] = y
                    heapq.heappush(pq, (new_dist, nx, ny))
        
        self.last_seed_point = (seed_x, seed_y)
        self.distance_map = distance_map
        self.parent_map = parent_map
        
        return distance_map, parent_map
    
    def _calculate_edge_cost(self, x1, y1, x2, y2):
        """
        Calculate cost of edge between two adjacent pixels
        
        Args:
            x1, y1: First pixel
            x2, y2: Second pixel
        
        Returns:
            float: Edge cost
        """
        # Average cost of the two pixels
        cost1 = self.cost_map[y1, x1]
        cost2 = self.cost_map[y2, x2]
        avg_cost = (cost1 + cost2) / 2.0
        
        # Add Euclidean distance component
        dx = x2 - x1
        dy = y2 - y1
        distance = np.sqrt(dx*dx + dy*dy)
        
        # Total cost
        return avg_cost * distance
    
    def get_path_to_point(self, target_x, target_y, seed_x=None, seed_y=None):
        """
        Get optimal path from seed point to target point
        
        Args:
            target_x, target_y: Target point
            seed_x, seed_y: Seed point (uses last seed if None)
        
        Returns:
            list: List of (x, y) points along path
        """
        # Use cached seed if not provided
        if seed_x is None or seed_y is None:
            if self.last_seed_point is None:
                return []
            seed_x, seed_y = self.last_seed_point
        
        # Recompute if seed changed
        if self.last_seed_point != (seed_x, seed_y):
            self.compute_paths_from_seed(seed_x, seed_y)
        
        # Backtrack from target to seed
        path = []
        x, y = target_x, target_y
        
        # Safety counter to prevent infinite loops
        max_iterations = self.width * self.height
        iterations = 0
        
        while (x, y) != (seed_x, seed_y) and iterations < max_iterations:
            path.append((x, y))
            
            # Get parent
            px = self.parent_map[y, x, 0]
            py = self.parent_map[y, x, 1]
            
            # Check if valid parent
            if px == -1 or py == -1:
                # No path found
                return []
            
            x, y = int(px), int(py)
            iterations += 1
        
        # Add seed point
        path.append((seed_x, seed_y))
        
        # Reverse to get path from seed to target
        path.reverse()
        
        return path
    
    def get_live_wire_path(self, anchor_points, current_x, current_y):
        """
        Get complete path through all anchor points to current cursor position
        
        Args:
            anchor_points: List of (x, y) anchor points
            current_x, current_y: Current cursor position
        
        Returns:
            list: Complete path as list of (x, y) points
        """
        if not anchor_points:
            return []
        
        complete_path = []
        
        # Path through all anchor points
        for i in range(len(anchor_points) - 1):
            x1, y1 = anchor_points[i]
            x2, y2 = anchor_points[i + 1]
            
            # Compute path segment
            self.compute_paths_from_seed(x1, y1)
            segment = self.get_path_to_point(x2, y2, x1, y1)
            
            # Add to complete path (skip first point to avoid duplicates)
            if complete_path:
                segment = segment[1:]
            complete_path.extend(segment)
        
        # Path from last anchor to current cursor
        if anchor_points:
            last_x, last_y = anchor_points[-1]
            self.compute_paths_from_seed(last_x, last_y)
            final_segment = self.get_path_to_point(current_x, current_y, last_x, last_y)
            
            if complete_path and final_segment:
                final_segment = final_segment[1:]
            complete_path.extend(final_segment)
        
        return complete_path
    
    def update_cost_map(self, new_cost_map):
        """
        Update the cost map (invalidates cache)
        
        Args:
            new_cost_map: New cost map
        """
        self.cost_map = new_cost_map
        self.height, self.width = new_cost_map.shape
        
        # Invalidate cache
        self.last_seed_point = None
        self.distance_map = None
        self.parent_map = None
    
    def get_snap_point(self, x, y, search_radius=10):
        """
        Find nearest strong edge point within search radius
        
        Args:
            x, y: Input point
            search_radius: Search radius in pixels
        
        Returns:
            tuple: (snap_x, snap_y) or original point if no edge found
        """
        # Extract search region
        x1 = max(0, x - search_radius)
        y1 = max(0, y - search_radius)
        x2 = min(self.width, x + search_radius + 1)
        y2 = min(self.height, y + search_radius + 1)
        
        region = self.cost_map[y1:y2, x1:x2]
        
        # Find minimum cost point in region
        min_idx = np.unravel_index(np.argmin(region), region.shape)
        
        snap_y = y1 + min_idx[0]
        snap_x = x1 + min_idx[1]
        
        return snap_x, snap_y
