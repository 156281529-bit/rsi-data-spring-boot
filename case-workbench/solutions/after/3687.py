class Solution:
    def longestSpecialPath(self, edges, nums):
        graph = [[] for _ in nums]
        for u, v, weight in edges:
            graph[u].append((v, weight))
            graph[v].append((u, weight))
        last = {}
        distances = []
        best_length, best_nodes = 0, 1
        # Exit events restore the path state before visiting a sibling.
        stack = [(True, 0, -1, 0, 0)]
        while stack:
            enter, node, parent, distance, boundary = stack.pop()
            value = nums[node]
            if not enter:
                if boundary < 0:
                    del last[value]
                else:
                    last[value] = boundary
                distances.pop()
                continue
            depth = len(distances)
            old_depth = last.get(value, -1)
            boundary = max(boundary, old_depth + 1)
            distances.append(distance)
            last[value] = depth
            length = distance - distances[boundary]
            nodes = depth - boundary + 1
            if length > best_length or (length == best_length and nodes < best_nodes):
                best_length, best_nodes = length, nodes
            stack.append((False, node, parent, 0, old_depth))
            for child, weight in graph[node]:
                if child != parent:
                    stack.append((True, child, node, distance + weight, boundary))
        return [best_length, best_nodes]
