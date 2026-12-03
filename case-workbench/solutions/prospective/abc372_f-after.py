import sys

# Set recursion depth just in case
sys.setrecursionlimit(2000)

def solve():
    # Read all input from stdin
    input_data = sys.stdin.read().split()
    
    if not input_data:
        return

    iterator = iter(input_data)
    
    try:
        N = int(next(iterator))
        M = int(next(iterator))
        K = int(next(iterator))
    except StopIteration:
        return

    extra_edges = []
    for _ in range(M):
        u = int(next(iterator))
        v = int(next(iterator))
        extra_edges.append((u, v))

    if M == 0:
        # Only cycle edges. Exactly 1 path.
        print(1)
        return

    MOD = 998244353
    
    # Identify sources (vertices that are start of an extra edge)
    sources = set()
    for u, v in extra_edges:
        sources.add(u)
    
    U = sorted(list(sources))
    R = len(U)
    u_to_id = {u: i for i, u in enumerate(U)}
    
    # Precompute edge list with mapped source ids
    # edge_list: list of (src_id, dest_vertex)
    edge_list = []
    out_deg = [0] * R
    
    for u, v in extra_edges:
        idx = u_to_id[u]
        edge_list.append((idx, v))
        out_deg[idx] += 1
        
    # sum_dp[src_id][rem] stored in 1D array
    # Size R * N
    # Initialize with zeros
    sum_dp = [0] * (R * N)
    
    # dp_current for current k
    dp_current = [0] * R
    
    total_ans = 1  # Base case: path with 0 extra edges (the pure cycle path)
    
    # Handle k=0
    # dp[0][1] = 1 if 1 in U else 0. 
    # This represents the number of ways to be at vertex 1 after 0 steps having used some extra edges?
    # No, dp[k][u] is defined as number of paths of length k ending at u.
    # The recurrence we derived: Total = 1 + sum_{t=0}^{K-1} S[t]
    # where S[t] = sum_{e=(x,y)} dp[t][x].
    # dp[t][x] includes paths that may have used extra edges before step t.
    # At t=0, we are at vertex 1. So dp[0][1] = 1, others 0.
    # If 1 is in U, then S[0] includes dp[0][1] * (number of edges from 1).
    
    if 1 in u_to_id:
        idx1 = u_to_id[1]
        # rem = 0 % N = 0
        sum_dp[idx1 * N + 0] = 1
        # Add to total_ans: S[0]
        s0 = out_deg[idx1]
        total_ans = (total_ans + s0) % MOD
    
    # Precompute U values for fast access
    U_vals = U
    
    # Precompute k_minus_1_mod to avoid repeated calculation? 
    # Not strictly necessary but clean.
    
    # Main loop k from 1 to K
    # We need to compute dp[k][u] for u in U, update sum_dp, and add S[k] to total_ans.
    # Note: The loop for total_ans sums S[t] for t from 0 to K-1.
    # So inside the loop for k, after computing dp[k], we compute S[k] and add it to total_ans IF k < K.
    # Wait, the formula was Total = 1 + sum_{t=0}^{K-1} S[t].
    # So we need S[0], S[1], ..., S[K-1].
    # In our loop, when we are at iteration k, we compute dp[k] (which is needed for S[k]).
    # Then if k < K, we add S[k] to total_ans.
    # Also we need to update sum_dp with dp[k] for future steps.
    
    for k in range(1, K + 1):
        current_S = 0
        k_mod_N = k % N
        target_base = k_mod_N + 1
        
        # k_minus_1_mod = (k - 1) % N
        k_minus_1_mod = (k - 1) % N
        
        for i in range(R):
            u_val = U_vals[i]
            
            # Base contribution: 1 if u_val is the vertex reached by pure cycle from 1 in k steps
            if u_val == target_base:
                val = 1
            else:
                val = 0
            
            # Sum contributions from edges
            # w = (k - 1 - u_val) % N
            # u_val is in 1..N.
            # u_mod = u_val % N (if u_val==N, u_mod=0)
            u_mod = u_val % N
            w = k_minus_1_mod - u_mod
            if w < 0:
                w += N
            
            s = 0
            for (x_idx, y) in edge_list:
                # pos = x_idx * N + (w + y) % N
                wy = w + y
                if wy >= N:
                    wy -= N
                # wy is now (w+y)%N
                pos = x_idx * N + wy
                s += sum_dp[pos]
            
            if s >= MOD:
                s %= MOD
            
            val = (val + s) % MOD
            dp_current[i] = val
            
            if val != 0 and out_deg[i] != 0:
                term = (val * out_deg[i]) % MOD
                current_S = (current_S + term) % MOD
        
        # Update sum_dp with dp[k] values
        rem_k = k % N
        for i in range(R):
            if dp_current[i] != 0:
                pos = i * N + rem_k
                sum_dp[pos] = (sum_dp[pos] + dp_current[i]) % MOD
        
        # Add S[k] to total_ans if k < K
        if k < K:
            total_ans = (total_ans + current_S) % MOD

    print(total_ans)

if __name__ == '__main__':
    solve()
