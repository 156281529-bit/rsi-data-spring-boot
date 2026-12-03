import sys
from collections import defaultdict

def count_not_containing(positions, N):
    """Count subarrays not containing any value at the given positions."""
    if not positions:
        return N * (N + 1) // 2
    
    positions = sorted(positions)
    not_containing = 0
    
    # Before first position
    not_containing += positions[0] * (positions[0] - 1) // 2
    
    # Between consecutive positions
    for i in range(len(positions) - 1):
        gap = positions[i + 1] - positions[i] - 1
        not_containing += gap * (gap + 1) // 2
    
    # After last position
    gap = N - positions[-1]
    not_containing += gap * (gap + 1) // 2
    
    return not_containing

def solve():
    data = sys.stdin.read().split()
    N = int(data[0])
    A = [int(x) for x in data[1:N+1]]
    
    # Store positions for each value (1-indexed)
    positions = defaultdict(list)
    for i, v in enumerate(A, 1):
        positions[v].append(i)
    
    total_subarrays = N * (N + 1) // 2
    
    # Key insight: f(L,R) = |S| - (number of consecutive pairs in S)
    # where S is the set of distinct values in subarray A[L:R+1]
    # 
    # Sum over all subarrays: sum |S| - sum (number of consecutive pairs)
    
    # Count sum of |S| over all subarrays
    # = sum over all values v of (number of subarrays containing v)
    sum_distinct = 0
    for v in range(1, N + 1):
        if v not in positions:
            continue
        not_containing = count_not_containing(positions[v], N)
        sum_distinct += total_subarrays - not_containing
    
    # Count sum of consecutive pairs over all subarrays
    # = sum over all consecutive pairs (v, v+1) of (number of subarrays containing both)
    # Using inclusion-exclusion: |A ∩ B| = total - |not A| - |not B| + |not A ∩ not B|
    sum_consecutive = 0
    for v in range(1, N):
        if v not in positions or (v + 1) not in positions:
            continue
        
        not_v = count_not_containing(positions[v], N)
        not_v1 = count_not_containing(positions[v + 1], N)
        
        # Subarrays containing neither v nor v+1
        merged_positions = sorted(positions[v] + positions[v + 1])
        not_neither = count_not_containing(merged_positions, N)
        
        # Subarrays containing both = total - not_v - not_v1 + not_neither
        both = total_subarrays - not_v - not_v1 + not_neither
        sum_consecutive += both
    
    print(sum_distinct - sum_consecutive)

solve()