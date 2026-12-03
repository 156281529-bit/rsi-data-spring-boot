import sys
from collections import defaultdict

def solve():
    data = sys.stdin.read().split()
    N = int(data[0])
    A = [int(x) for x in data[1:N+1]]
    
    # Store positions for each value (1-indexed)
    positions = defaultdict(list)
    for i, v in enumerate(A, 1):
        positions[v].append(i)
    
    # Store first and last occurrence of each value
    first = {}
    last = {}
    for v, pos in positions.items():
        first[v] = pos[0]
        last[v] = pos[-1]
    
    total_subarrays = N * (N + 1) // 2
    
    # Count subarrays containing each value
    # For value v at positions p_1, p_2, ..., p_k:
    # Subarrays not containing v are those entirely in gaps between positions
    sum_distinct = 0
    for v in range(1, N + 1):
        if v not in positions:
            continue
        pos = positions[v]
        not_containing = 0
        # Before first occurrence
        not_containing += pos[0] * (pos[0] - 1) // 2
        # Between consecutive occurrences
        for i in range(len(pos) - 1):
            gap = pos[i + 1] - pos[i] - 1
            not_containing += gap * (gap + 1) // 2
        # After last occurrence
        gap = N - pos[-1]
        not_containing += gap * (gap + 1) // 2
        sum_distinct += total_subarrays - not_containing
    
    # Count subarrays containing both v and v+1
    # For subarray [L,R] to contain both v and v+1:
    # L <= min(last[v], last[v+1]) and R >= max(first[v], first[v+1]) and L <= R
    sum_consecutive = 0
    for v in range(1, N):
        if v not in first or (v + 1) not in first:
            continue
        L_max = min(last[v], last[v + 1])
        R_min = max(first[v], first[v + 1])
        # Count pairs (L, R) with 1 <= L <= L_max, R_min <= R <= N, L <= R
        if L_max < R_min:
            # L < R_min <= R always, so L <= R always satisfied
            sum_consecutive += L_max * (N - R_min + 1)
        else:
            # Total pairs minus invalid pairs where L > R
            total = L_max * (N - R_min + 1)
            invalid = (L_max - R_min) * (L_max - R_min + 1) // 2
            sum_consecutive += total - invalid
    
    print(sum_distinct - sum_consecutive)

solve()
