import sys

# Increase recursion depth just in case, though we use iterative approach
sys.setrecursionlimit(200005)

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read().split()
    
    if not input_data:
        return

    iterator = iter(input_data)
    
    try:
        N = int(next(iterator))
        M = int(next(iterator))
        
        A = [int(next(iterator)) for _ in range(N)]
        B = [int(next(iterator)) for _ in range(N)]
    except StopIteration:
        return

    # Special case: M = 2
    # With M=2, the only valid sequences are alternating 0,1,0,1... or 1,0,1,0...
    # Any move on an element A_i changes it to (A_i +/- 1) % 2, which equals its neighbors.
    # Thus, no moves are possible without violating the "good sequence" property immediately.
    # We can only succeed if A is already equal to B.
    if M == 2:
        if A == B:
            print(0)
        else:
            print(-1)
        return

    # For M >= 3:
    # Let x_i be the net integer displacement for A_i to reach B_i.
    # B_i = (A_i + x_i) % M
    # The minimal non-negative forward distance:
    # fwd[i] = (B[i] - A[i]) % M
    # The corresponding backward distance (negative):
    # bwd[i] = fwd[i] - M
    #
    # We have two candidate values for x_i: fwd[i] or bwd[i].
    #
    # Constraint derived from adjacency:
    # For any adjacent pair (i, i+1), the difference D_i = (A_{i+1} - A_i) % M must never become 0 mod M.
    # The initial difference is D_start = (A[i+1] - A[i]) % M.
    # The final difference is D_end = (B[i+1] - B[i]) % M.
    # Since A and B are good sequences, D_start != 0 and D_end != 0.
    #
    # The change in the difference value (in integer arithmetic, tracking the path) is:
    # delta_diff = x_{i+1} - x_i.
    #
    # To avoid hitting 0 mod M during the transition, the path of the difference value
    # from D_start to D_end must not cross a multiple of M.
    # Since D_start and D_end are in [1, M-1], the direct integer path between them
    # (without wrapping around M) stays within [1, M-1] and is safe.
    # Any path that wraps around (adds or subtracts M) would necessarily cross 0 mod M.
    #
    # Therefore, we MUST have:
    # x_{i+1} - x_i = (B[i+1] - B[i]) - (A[i+1] - A[i])
    # Let target_diff[i] = (B[i+1] - B[i]) - (A[i+1] - A[i]).
    # This is an exact integer equality, not modular.
    #
    # This gives us a linear constraint propagation:
    # x_{i+1} = x_i + target_diff[i]
    #
    # Since x_0 has exactly two possibilities (fwd[0] or bwd[0]), we can try both.
    # Once x_0 is fixed, all x_i are determined.
    # We then check if each determined x_i matches either fwd[i] or bwd[i].
    # If a valid assignment exists, we calculate the cost sum(|x_i|).
    # We take the minimum cost over the valid assignments.

    fwd = [(B[i] - A[i]) % M for i in range(N)]
    bwd = [f - M for f in fwd]
    
    # Precompute the required differences
    # T[i] corresponds to the constraint between i and i+1
    T = []
    for i in range(N - 1):
        val = (B[i+1] - B[i]) - (A[i+1] - A[i])
        T.append(val)
    
    def check(start_val):
        current_x = start_val
        total_cost = abs(current_x)
        
        # Check index 0 validity (implicitly true since we picked from candidates, but good for logic flow)
        if current_x != fwd[0] and current_x != bwd[0]:
            return None
            
        for i in range(N - 1):
            next_x = current_x + T[i]
            
            # Check if next_x is a valid candidate for index i+1
            if next_x == fwd[i+1]:
                total_cost += abs(next_x)
            elif next_x == bwd[i+1]:
                total_cost += abs(next_x)
            else:
                return None
            
            current_x = next_x
            
        return total_cost

    ans = float('inf')
    found = False
    
    # Try starting with forward move for index 0
    res1 = check(fwd[0])
    if res1 is not None:
        ans = min(ans, res1)
        found = True
        
    # Try starting with backward move for index 0
    # Optimization: if fwd[0] == 0, then bwd[0] = -M. 
    # If fwd[0] != 0, they are distinct.
    # Even if fwd[0] == 0, we must try -M because the constraints might force a full loop.
    res2 = check(bwd[0])
    if res2 is not None:
        ans = min(ans, res2)
        found = True
        
    if not found:
        print(-1)
    else:
        print(ans)

if __name__ == '__main__':
    solve()
