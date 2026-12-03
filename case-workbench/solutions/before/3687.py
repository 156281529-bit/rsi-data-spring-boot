from typing import List

class Solution:
    def longestSpecialPath(self, edges: List[List[int]], nums: List[int]) -> List[int]:
        n = len(nums)
        
        # Build adjacency list with edge lengths
        adj = [[] for _ in range(n)]
        for u, v, length in edges:
            adj[u].append((v, length))
            adj[v].append((u, length))
        
        # Build tree structure (parent-child relationships) using BFS from root 0
        children = [[] for _ in range(n)]
        edge_length = [0] * n  # edge_length[i] = length of edge from parent to i
        visited = [False] * n
        queue = [0]
        visited[0] = True
        
        while queue:
            node = queue.pop(0)
            for neighbor, length in adj[node]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    children[node].append(neighbor)
                    edge_length[neighbor] = length
                    queue.append(neighbor)
        
        max_length = 0
        min_nodes = 1
        
        def dfs(node, dist_from_root, path, value_positions):
            nonlocal max_length, min_nodes
            
            val = nums[node]
            
            # Find the earliest valid starting position
            # If current value exists in path, we can only start after its last occurrence
            if val in value_positions and value_positions[val]:
                start_idx = value_positions[val][-1] + 1
            else:
                start_idx = 0
            
            # Check all valid starting positions for paths ending at current node
            for i in range(start_idx, len(path) + 1):
                if i == len(path):
                    # Path is just the current node
                    path_length = 0
                    node_count = 1
                else:
                    # Path from path[i] to current node
                    path_length = dist_from_root - path[i][1]
                    node_count = len(path) - i + 1
                
                if path_length > max_length:
                    max_length = path_length
                    min_nodes = node_count
                elif path_length == max_length:
                    min_nodes = min(min_nodes, node_count)
            
            # Add current node to path
            path.append((node, dist_from_root))
            if val not in value_positions:
                value_positions[val] = []
            value_positions[val].append(len(path) - 1)
            
            # Recurse to children
            for child in children[node]:
                dfs(child, dist_from_root + edge_length[child], path, value_positions)
            
            # Backtrack
            value_positions[val].pop()
            if not value_positions[val]:
                del value_positions[val]
            path.pop()
        
        dfs(0, 0, [], {})
        
        return [max_length, min_nodes]