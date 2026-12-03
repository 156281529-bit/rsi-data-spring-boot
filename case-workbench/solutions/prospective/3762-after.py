class Solution:
    def maxScore(self, points: List[int], m: int) -> int:
        n = len(points)
        
        # If m < n, we cannot even visit every index once (need at least n moves to reach index n-1 from -1)
        if m < n:
            return 0
        
        # Binary search on the answer X (the minimum score)
        # Lower bound: 0 (always achievable)
        # Upper bound: m * max(points) (rough upper bound, can be tighter but safe)
        low = 0
        high = m * max(points)
        ans = 0
        
        while low <= high:
            mid = (low + high) // 2
            
            # Check if it's possible to achieve minimum score >= mid
            # Required visits for each index i: ceil(mid / points[i])
            req = [(mid + p - 1) // p for p in points]
            
            # Calculate minimum moves required to satisfy these visit counts
            # We model the problem as finding non-negative integers b_0, b_1, ..., b_{n-2}
            # such that:
            #   c_0 = 1 + b_0 >= req[0]
            #   c_i = b_{i-1} + b_i + 1 >= req[i] for 0 < i < n-1
            #   c_{n-1} = b_{n-2} + 1 >= req[n-1]
            # And total moves T = n + 2 * sum(b_i)
            #
            # To minimize sum(b_i), we can solve greedily:
            # Let b_i be the number of back-and-forth traversals on edge (i, i+1).
            # Constraints:
            #   b_0 >= req[0] - 1
            #   b_{i-1} + b_i >= req[i] - 1  for i in 1..n-2
            #   b_{n-2} >= req[n-1] - 1
            
            # We can compute the minimal b_i sequence greedily from left to right.
            # b_0 must be at least req[0] - 1.
            # Then b_1 must be at least req[1] - 1 - b_0, etc.
            # However, the last constraint might not be satisfied.
            # Actually, the minimal sum is achieved by:
            #   b_0 = max(0, req[0] - 1)
            #   b_i = max(0, req[i] - 1 - b_{i-1}) for i=1..n-2
            # But this might violate the last constraint b_{n-2} >= req[n-1] - 1.
            # If it does, we need to increase some b_i. The most efficient way is to increase b_{n-2} directly?
            # Or propagate? Actually, increasing b_{n-2} by delta increases the sum by delta and satisfies the last constraint.
            # But it might also help the second-to-last constraint? No, the second-to-last constraint is b_{n-3} + b_{n-2} >= req[n-2]-1.
            # If we already satisfied it, increasing b_{n-2} keeps it satisfied.
            # So the algorithm:
            #   Compute b_i greedily from left to right.
            #   Then adjust b_{n-2} to satisfy the last constraint if needed.
            
            b = [0] * (n - 1)
            
            # Constraint for index 0
            b[0] = max(0, req[0] - 1)
            
            # Constraints for indices 1 to n-2
            for i in range(1, n - 1):
                # c_i = b[i-1] + b[i] + 1 >= req[i]  => b[i] >= req[i] - 1 - b[i-1]
                needed = req[i] - 1 - b[i-1]
                b[i] = max(0, needed)
            
            # Constraint for index n-1: c_{n-1} = b[n-2] + 1 >= req[n-1] => b[n-2] >= req[n-1] - 1
            if b[n-2] < req[n-1] - 1:
                b[n-2] = req[n-1] - 1
            
            total_moves = n + 2 * sum(b)
            
            if total_moves <= m:
                ans = mid
                low = mid + 1
            else:
                high = mid - 1
        
        return ans
