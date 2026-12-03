```python
import sys

# Set recursion depth just in case, though we will use iterative DP
sys.setrecursionlimit(10**6)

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

    # Adjacency list for extra edges (M edges)
    # extra_edges[u] contains list of v such that there is an edge u -> v (not the cycle edge)
    extra_edges = [[] for _ in range(N + 1)]
    
    for _ in range(M):
        u = int(next(iterator))
        v = int(next(iterator))
        extra_edges[u].append(v)

    MOD = 998244353

    # dp[k][u] = number of ways to reach vertex u after k steps.
    # However, K and N are up to 2*10^5, so O(K*N) is too slow (4*10^10).
    # We need a more efficient approach.
    # Notice M is small (<= 50).
    # The graph consists of a main cycle 1->2->...->N->1 and M extra edges.
    # Without extra edges, the path is deterministic: starting at 1, after k steps, you are at (1 + k - 1) % N + 1.
    # With extra edges, we can "jump" off the cycle.
    # Let's define the state by how many extra edges we have taken.
    # But simply counting extra edges isn't enough because the position matters.
    
    # Alternative approach:
    # Let f(k, u) be the number of ways to reach u at step k.
    # f(k, u) = f(k-1, u-1) [from cycle edge, where u-1 wraps around] + sum(f(k-1, p) for p in predecessors via extra edges)
    # This still looks like O(K*N) if we iterate all u.
    
    # Let's reframe. Most vertices only have one incoming edge (from the cycle).
    # Only vertices that are destinations of extra edges have >1 incoming edges.
    # Let S be the set of vertices that are destinations of at least one extra edge. |S| <= M.
    # Also, we start at vertex 1.
    # If we never take an extra edge, we follow the cycle.
    # If we take an extra edge, we jump to some vertex v. From v, we continue along the cycle until we potentially take another extra edge.
    
    # Let's consider the times we take an extra edge.
    # Suppose we take an extra edge at step t (moving from x to y where x->y is an extra edge).
    # Before step t, we must have been following the cycle from the start or from a previous jump.
    # After landing on y at step t, we follow the cycle again until the next jump.
    
    # Let's define DP state based on the number of steps and the last "event".
    # An event is either "Start" or "Taking an extra edge".
    # Since M is small, maybe we can iterate over the sequence of extra edges used?
    # The number of extra edges used can be up to K. That's too many.
    
    # Let's go back to the recurrence:
    # dp[k][u] = dp[k-1][prev_cycle(u)] + sum(dp[k-1][p] for p in extra_predecessors(u))
    # where prev_cycle(u) is the vertex v such that v->u is the cycle edge.
    # Specifically, if u = 1, prev_cycle(u) = N. Else prev_cycle(u) = u-1.
    
    # Let base[k][u] be the number of ways to reach u at step k using ONLY cycle edges.
    # base[k][u] = 1 if u == (start + k - 1) % N + 1 else 0. (Here start=1)
    # Actually, since we start at 1, base[k][u] = 1 if u == (k % N) + 1? 
    # Step 0: at 1. (1 + 0 - 1) % N + 1 = 1. Correct.
    # Step 1: at 2. (1 + 1 - 1) % N + 1 = 2. Correct.
    # So base[k][u] = 1 if u == (k % N) + 1 else 0.
    
    # Now consider the effect of extra edges.
    # Let E be the set of extra edges (x, y).
    # If we use an extra edge (x, y) at step t (meaning we move x->y at step t),
    # then we must have reached x at step t-1.
    # The number of ways to reach x at step t-1 is dp[t-1][x].
    # These ways contribute to dp[t][y].
    # But dp[t-1][x] itself includes paths that used extra edges earlier.
    
    # Let's decompose dp[k][u] into:
    # dp[k][u] = base_ways(k, u) + sum over all extra edges e=(x,y) and time t (1<=t<=k) of:
    #            (ways to reach x at t-1) * (ways to go from y to u in k-t steps using ONLY cycle edges?? No)
    # This decomposition is tricky because after jumping to y, we can take more extra edges.
    
    # Let's try a different DP formulation.
    # Let A[k] be the total number of valid paths of length k. This is sum_u dp[k][u]. Not directly helpful.
    # Let's focus on the "extra edge usage".
    # Any path is a sequence of cycle segments interrupted by extra edges.
    # Path: Start -> (cycle) -> v1 --(extra)--> w1 -> (cycle) -> v2 --(extra)--> w2 ... -> (cycle) -> end.
    # Suppose we use j extra edges at steps t1, t2, ..., tj.
    # At step ti, we traverse edge (vi, wi).
    # Then vi must be reached at step ti-1.
    # The segment from start to v1 uses only cycle edges? No, v1 could be reached via previous extra edges.
    # Wait, the structure is:
    # Start at 1.
    # Follow cycle for s0 steps. Reach node u0.
    # Take extra edge (u0, v0). (Step count increases by 1). Now at v0.
    # Follow cycle for s1 steps. Reach node u1.
    # Take extra edge (u1, v1). Now at v1.
    # ...
    # Follow cycle for sj steps. Reach final node.
    # Total steps = s0 + 1 + s1 + 1 + ... + 1 + sj = (sum si) + j = K.
    # So sum si = K - j.
    # The condition is that if we follow cycle for s steps from node u, we land on (u + s - 1) % N + 1?
    # Let's refine the "follow cycle" function.
    # If we are at node u and take s steps along the cycle, we end up at node (u + s - 1) % N + 1?
    # Example: N=6. At 1. s=1 -> 2. (1+1-1)%6+1 = 2. Correct.
    # s=0 -> 1. (1+0-1)%6+1 = 1. Correct.
    # So destination = (u + s - 1) % N + 1.
    # But wait, the problem says "At each vertex, he can move to any vertex to which there is an outgoing edge".
    # The cycle edge is ALWAYS available. Extra edges are additional options.
    # So a path is defined by the sequence of choices.
    # If we decide to take an extra edge at a specific moment, that's a choice.
    # If we don't, we MUST take the cycle edge? No, if there are multiple extra edges from u, we can choose any.
    # But if we choose NOT to take an extra edge, we must take the cycle edge (since it's the only other option? No, the problem says "any vertex to which there is an outgoing edge").
    # The outgoing edges from u are: { (u, u%N+1) } U { (u, y) for each extra edge starting at u }.
    # So if we don't pick an extra edge, we pick the cycle edge. There is exactly one cycle edge.
    # So yes, "not taking an extra edge" implies taking the cycle edge.
    
    # So the path structure is indeed:
    # Sequence of (cycle_steps, extra_edge_choice).
    # Let's define dp[j][last_node] = number of ways to have used exactly j extra edges and currently be at last_node immediately AFTER taking the j-th extra edge.
    # But "currently be at last_node" is not enough, we need to know the step count to ensure total steps = K.
    # However, the step count is determined by the number of cycle steps taken.
    # Let's change state:
    # Let f[j][v] = number of paths that have used exactly j extra edges, and the LAST extra edge taken landed at vertex v.
    # What about the step count?
    # If we know we used j extra edges, and the last one landed at v at step T, then we need to take K-T more steps using only cycle edges.
    # But T varies.
    
    # Let's reconsider the contribution of each extra edge usage.
    # Let Ways(k, u) be the number of paths of length k ending at u.
    # Ways(k, u) = Ways_cycle_only(k, u) + Sum_{e=(x,y) in Extra} Sum_{t=1..k} [ Ways(t-1, x) * Ways_cycle_only(k-t, y->u) ]
    # Where Ways_cycle_only(s, a->b) is 1 if b is reachable from a in s steps via cycle, else 0.
    # Actually, Ways_cycle_only(s, a->b) is 1 if b == (a + s - 1) % N + 1, else 0.
    # And Ways_cycle_only(k, u) is 1 if u == (1 + k - 1) % N + 1, else 0. (Starting from 1).
    
    # Let's verify the recurrence.
    # Any path either:
    # 1. Never uses an extra edge. Count = Ways_cycle_only(k, u).
    # 2. Uses at least one extra edge. Let the LAST extra edge used be e=(x,y) at step t.
    #    Then the path is: (path of length t-1 ending at x) + (edge x->y) + (path of length k-t from y to u using ONLY cycle edges).
    #    Why "only cycle edges" for the suffix? Because if the suffix used an extra edge, then that would be the last extra edge, contradicting that e is the last.
    #    So the suffix must be purely cycle steps.
    #    And the prefix (length t-1 ending at x) can be ANY valid path (using any number of extra edges).
    #
    # So:
    # dp[k][u] = base[k][u] + sum_{e=(x,y)} sum_{t=1}^{k} dp[t-1][x] * I( cycle_path(y, k-t) ends at u )
    # where base[k][u] = 1 if u == (k % N) + 1 else 0.
    # I(condition) is 1 if true, 0 else.
    # cycle_path(y, s) ends at u iff u == (y + s - 1) % N + 1.
    # Let target(s, y) = (y + s - 1) % N + 1.
    # Then dp[k][u] = base[k][u] + sum_{e=(x,y)} sum_{t=1}^{k} dp[t-1][x] * [u == target(k-t, y)]
    
    # We need the total number of paths of length K, which is Sum_u dp[K][u].
    # Total = Sum_u base[K][u] + Sum_u sum_{e=(x,y)} sum_{t=1}^{K} dp[t-1][x] * [u == target(K-t, y)]
    # Note Sum_u base[K][u] = 1 (since exactly one u satisfies the condition).
    # Swap sums in the second term:
    # Sum_{e=(x,y)} sum_{t=1}^{K} dp[t-1][x] * (Sum_u [u == target(K-t, y)])
    # The inner sum over u is 1, because for fixed t and y, target(K-t, y) is a specific vertex.
    # So Total = 1 + sum_{e=(x,y)} sum_{t=1}^{K} dp[t-1][x]
    # Total = 1 + sum_{t=0}^{K-1} sum_{e=(x,y)} dp[t][x]
    # Let S[t] = sum_{e=(x,y)} dp[t][x]. This is the sum of ways to reach the source of any extra edge at step t.
    # Then Answer = 1 + sum_{t=0}^{K-1} S[t].
    
    # Now we need to compute dp[t][x] efficiently.
    # From the recurrence for dp[k][u]:
    # dp[k][u] = base[k][u] + sum_{e=(x,y)} sum_{t=1}^{k} dp[t-1][x] * [u == (y + k - t - 1) % N + 1]
    # Let's rewrite the condition: u == (y + k - t - 1) % N + 1
    # <=> (u - 1) == (y + k - t - 1) % N
    # <=> (u - y) % N == (k - t) % N
    # <=> t == k - (u - y) mod N (roughly)
    # More precisely, let d = (u - y) % N. If d < 0, d += N.
    # Then we need (k - t) % N == d.
    # So t ≡ k - d (mod N).
    # Also 1 <= t <= k.
    # So t can be k-d, k-d-N, k-d-2N, ... as long as t >= 1.
    
    # So dp[k][u] = base[k][u] + sum_{e=(x,y)} sum_{j>=0, t=k-d-j*N >= 1} dp[t-1][x]
    # where d = (u - y) % N.
    
    # We need to compute dp[k][u] for all k up to K and all u that are sources of extra edges?
    # Actually, we only need dp[t][x] where x is a source of some extra edge, to compute S[t].
    # Let Sources = { x | exists e=(x,y) in Extra }. Size <= M.
    # We need dp[t][x] for x in Sources, t from 0 to K-1.
    # To compute dp[t][x], we need values of dp[...][...] from previous steps.
    # The recurrence for dp[k][u] depends on dp[t-1][x] where t < k.
    # Specifically, t = k - d - j*N.
    # So dp[k][u] depends on dp[k - d - 1 - j*N][x].
    # Since d >= 0, the index is strictly less than k.
    # So we can compute dp iteratively for k = 0, 1, ..., K.
    # But we only care about u in Sources?
    # Wait, the recurrence for dp[k][u] requires u to be arbitrary?
    # No, we only need dp[k][x] for x in Sources.
    # But to compute dp[k][x] (where x is in Sources), we need to sum over all extra edges e'=(x', y') and all valid t.
    # The term involves dp[t-1][x']. Here x' is the source of e'. So x' is in Sources.
    # So if we maintain dp[k][u] only for u in Sources, is that sufficient?
    # Let's check the recurrence again.
    # dp[k][u] = base[k][u] + sum_{e'=(x', y')} sum_{t} dp[t-1][x'] * [u == target(k-t, y')]
    # We want to compute this for u in Sources.
    # The RHS involves dp[t-1][x'] where x' is in Sources.
    # So yes! We only need to track dp values for vertices in Sources.
    # Let U = Sources. |U| <= M <= 50.
    # We can compute dp[k][u] for all u in U and k from 0 to K.
    # Complexity: O(K * |Extra| * (K/N)).
    # The inner sum over t has roughly K/N terms.
    # Total complexity: O(K * M * (K/N)).
    # Given K=2e5, N=2e5, M=50. K/N ~ 1.
    # So complexity is O(K * M). 2e5 * 50 = 1e7. This is acceptable.
    
    # Algorithm:
    # 1. Identify U = set of all x such that (x, y) is an extra edge.
    # 2. Precompute the list of extra edges.
    # 3. Initialize dp[0..K][u] for u in U. (Use a dictionary or array mapped by u).
    #    dp[0][1] = 1 if 1 in U else 0. All others 0.
    #    Wait, dp[0][u] is number of paths of length 0 ending at u.
    #    Path of length 0: start at 1. So dp[0][1] = 1, others 0.
    #    If 1 is not in U, we still might need dp[0][1] for the recurrence?
    #    Yes, if 1 is a source of an extra edge, we need it. If not, do we?
    #    The recurrence for dp[k][u] (u in U) sums dp[t-1][x'] where x' in U.
    #    So we only need dp values for sources.
    #    But what if 1 is not a source? Then dp[0][1] is not stored?
    #    But if 1 is not a source, then no extra edge starts at 1.
    #    However, the term dp[t-1][x'] requires x' to be a source.
    #    So if 1 is not a source, then dp[0][1] is never accessed as a "source value"?
    #    Wait, if an extra edge starts at 1, then 1 is in U.
    #    If no extra edge starts at 1, then 1 is not in U.
    #    In that case, can we ever use an extra edge at step 1?
    #    Only if we are at a source at step 0. Step 0 we are at 1.
    #    So if 1 is not a source, we cannot take an extra edge at step 1.
    #    So dp[0][x'] for x' in U will be 0 (since 1 not in U).
    #    So it's consistent. We only store dp[k][u] for u in U.
    
    # 4. For k from 1 to K:
    #    For each u in U:
    #       val = base[k][u]  (1 if u == (k % N) + 1 else 0)
    #       For each extra edge e=(x, y):
    #          d = (u - y) % N
    #          We need sum of dp[t-1][x] for t = k-d, k-d-N, k-d-2N, ... >= 1.
    #          Let idx = t-1. So idx = k-d-1, k-d-1-N, ... >= 0.
    #          So we sum dp[idx][x] for idx = k-d-1, k-d-1-N, ... >= 0.
    #       dp[k][u] = val + sum_over_edges(...)
    #
    # 5. Compute Answer = 1 + sum_{t=0}^{K-1} sum_{e=(x,y)} dp[t][x].
    #    Note: if t=0, dp[0][x] is 1 if x==1 else 0.
    
    # Optimization:
    # The inner sum is over indices with step N.
    # We can maintain prefix sums modulo N for each source x.
    # Let P[x][r] be a list where P[x][r][m] = sum_{j=0..m} dp[r + j*N][x].
    # But k increases sequentially.
    # Alternatively, for each x and each remainder r (0..N-1), we can maintain a running sum.
    # But N is large (2e5), we cannot have an array of size N for each x (50 * 2e5 = 1e7, which is okay actually).
    # Memory: 50 * 200000 * 4 bytes ~ 40 MB. Acceptable.
    # Or better:
    # For a fixed x, and fixed remainder rem = (k-d-1) % N, we want sum of dp[idx][x] where idx <= k-d-1 and idx % N == rem.
    # As k increments, the required index k-d-1 increments.
    # We can maintain an array `sum_dp[x][rem]` which stores the sum of dp[idx][x] for all processed idx such that idx % N == rem.
    # When we compute dp[k][u], for each edge (x,y):
    #   d = (u-y)%N
    #   target_idx = k - d - 1
    #   if target_idx < 0: continue
    #   rem = target_idx % N
    #   add sum_dp[x][rem] to val.
    # After computing dp[k][u] for all u in U, we update sum_dp[u][k % N] += dp[k][u] for each u in U.
    # Wait, we need to update sum_dp for the sources.
    # The values we just computed are dp[k][u] for u in U.
    # These will be used for future k' > k.
    # So after finishing step k, for each u in U, we do:
    #   r = k % N
    #   sum_dp[u][r] = (sum_dp[u][r] + dp[k][u]) % MOD
    
    # Steps refined:
    # - Map vertices in U to indices 0..len(U)-1 for easier array handling.
    # - Initialize sum_dp[len(U)][N] with zeros.
    # - Handle k=0 separately?
    #   dp[0][1] = 1 if 1 in U else 0.
    #   If 1 in U, update sum_dp[id(1)][0] += 1.
    #   Also accumulate S[0] for the final answer.
    # - Loop k from 1 to K:
    #   current_S = 0
    #   For each u in U:
    #      ways = 1 if u == (k % N) + 1 else 0
    #      For each edge (x, y) in Extra:
    #         if x not in U: continue (should not happen by definition)
    #         d = (u - y) % N
    #         t_minus_1 = k - d - 1
    #         if t_minus_1 >= 0:
    #            rem = t_minus_1 % N
    #            ways = (ways + sum_dp[id(x)][rem]) % MOD
    #      dp_k_u = ways
    #      Store dp_k_u temporarily.
    #      If u is a source (it is, since u in U), add dp_k_u to current_S?
    #      Wait, S[t] = sum_{e=(x,y)} dp[t][x].
    #      So we need to sum dp[k][x] weighted by the number of extra edges starting at x?
    #      No, S[t] = sum_{e in Extra} dp[t][e.source].
    #      If multiple edges start at x, x is counted multiple times.
    #      So let out_degree_extra[x] = number of extra edges starting at x.
    #      Then S[k] = sum_{x in U} dp[k][x] * out_degree_extra[x].
    #
    #   After computing all dp[k][u] for u in U:
    #      Update sum_dp: for each u in U, sum_dp[id(u)][k % N] += dp[k][u]
    #      Add S[k] to total_answer_accumulator.
    #
    # Final Answer = 1 + total_answer_accumulator.
    
    # Implementation details:
    # - Map U to 0..R-1.
    # - out_degree_extra array for mapped indices.
    # - extra_edges list as (mapped_x, y).
    # - sum_dp[R][N].
    
    # Edge cases:
    # - M=0. Then U is empty. Loop doesn't run. Answer = 1. Correct.
    # - K small.
    
    # Complexity:
    # Outer loop K.
    # Inner loop |U| <= M.
    # Inside: loop over Extra edges (M).
    # Total O(K * M^2).
    # M=50, M^2=2500. K=2e5. 5e8 operations. Might be tight for Python (2 seconds?).
    # 5e8 is too high for Python. Usually 1e7-1e8 is limit.
    # We need to optimize the inner loop.
    # The inner loop iterates over all extra edges for each u in U.
    # Can we reverse the loops?
    # For each edge e=(x,y), it contributes to dp[k][u] if u == (y + k - t - 1) % N + 1.
    # This means u is determined by y, k, t.
    # But we are iterating u.
    # Let's look at the contribution of a specific edge e=(x,y) to all u in U at step k.
    # It adds sum_dp[id(x)][rem] to dp[k][u] where rem = (k - d - 1) % N and d = (u-y)%N.
    # rem = (k - 1 - (u-y)) % N = (k - 1 - u + y) % N.
    # So for a fixed edge e=(x,y) and fixed k, it contributes to u if we look up sum_dp[id(x)][ (k-1-u+y)%N ].
    # We still have to iterate u in U and edges.
    # Is |U| * M really 2500? Yes.
    # 200000 * 2500 = 500,000,000.
    # In C++ this passes easily. In Python, it might TLE.
    # We need to be careful.
    # PyPy usually handles 1e8 simple ops in 1-2s. 5e8 is risky.
    # Can we reduce the constant factor?
    # Notice that we only care about u in U.
    # Maybe precompute something?
    # Or swap loops:
    # For each edge e=(x,y):
    #   For each u in U:
    #      ...
    # Same complexity.
    
    # Let's check constraints again. M <= 50.
    # Maybe the number of pairs (u, e) such that the transition is possible is smaller?
    # No, any edge can potentially contribute to any u depending on k.
    # However, note that d = (u-y)%N.
    # The term added is sum_dp[x][(k-1-d)%N].
    # We can precompute for each pair (x, u_in_U) the value shift = (y - u) % N?
    # No, y depends on the edge. Multiple edges from x can go to different y.
    # So for a fixed x, and fixed u, and different edges (x, y1), (x, y2)...
    # The shifts are different.
    # So we must iterate edges.
    
    # Is there any redundancy?
    # If multiple edges go from x to same y? Problem says "All of the N+M directed edges are distinct."
    # So (x,y) pairs are unique.
    # But multiple edges can start at x.
    # Let's group edges by source x.
    # edges_from[x] = [y1, y2, ...]
    # Then for u in U:
    #   for x in U:
    #      for y in edges_from[x]:
    #         ...
    # Still M iterations per u.
    
    # Maybe we can optimize the lookup?
    # We are doing: val += sum_dp[x][(k - 1 - (u - y)) % N]
    # = sum_dp[x][(k - 1 - u + y) % N]
    # Let C = (k - 1 - u) % N.
    # We need sum_dp[x][(C + y) % N].
    # If we had many y's, this is a gather operation.
    # Since M is small, maybe it's fine if we code efficiently.
    # Use local variables, avoid function calls in inner loop.
    # Use 1D array for sum_dp? sum_dp[x*N + rem].
    # Precompute mapping from u to index.
    # Precompute list of (x_idx, y) for all edges.
    
    # Let's hope 5e8 simple integer ops in PyPy passes. The time limit is likely 2s.
    # If not, we might need further optimization.
    # But note: N can be large, so we can't iterate N.
    # M is very small.
    # Maybe the test cases are weak or N is small in hard cases? No, N up to 2e5.
    # Wait, if N is large, then K/N is small.
    # But our complexity does not depend on K/N anymore because we used prefix sums (sum_dp).
    # The complexity is strictly O(K * |U| * M).
    # Worst case |U|=M=50.
    # 2e5 * 50 * 50 = 5e8.
    # In Python, this is dangerous.
    # Is there a way to avoid iterating all edges for all u?
    # Notice that we only add to dp[k][u].
    # Instead of pulling from edges, can we push?
    # For each edge e=(x,y), and for each u in U, we add to dp[k][u].
    # Same thing.
    
    # What if we aggregate by y?
    # No.
    # Let's reconsider the formula.
    # dp[k][u] = base + sum_{x in U} sum_{y in adj[x]} sum_dp[x][(k-1-u+y)%N]
    # = base + sum_{x in U} sum_{y in adj[x]} V[x][(k-1-u+y)%N]
    # Let W = k-1-u.
    # We need sum_{x} sum_{y} V[x][(W+y)%N].
    # This looks like a convolution if we view V[x] as a vector and we sum shifted versions.
    # But we only need this for specific W (depending on u).
    # And we do this for every k.
    # Since M is small, the number of y's is small.
    # Maybe we can't improve asymptotic, but constant factor matters.
    # Flatten the loops.
    # Precompute a list of tuples (x_idx, y) for all extra edges. Length M.
    # Precompute u_list (indices of U). Length R <= M.
    # Inner loop:
    # for u_idx, u_val in enumerate(u_list):
    #    w = (k - 1 - u_val) % N
    #    s = 0
    #    for (x_idx, y) in edge_list:
    #        s += sum_dp[x_idx][(w + y) % N]
    #    dp[u_idx] = (base + s) % MOD
    #
    # This is still M*R per k.
    # Can we precompute the shifts?
    # For a fixed x, and fixed u, the offset (y - u) % N depends on y.
    # If we fix x and u, and there are multiple y's, we access different positions in sum_dp[x].
    # No obvious optimization.
    # However, 5e8 operations in PyPy might pass if the operations are very simple (array access, add, mod).
    # Modulo is expensive. Do mod only at the end?
    # The values can grow large. Python handles big integers automatically, but it slows down.
    # We should mod frequently.
    # Maybe mod every few additions? Or rely on Python's big int and mod at the end of the sum?
    # Max sum is M * MOD ~ 50 * 1e9 = 5e10, which fits in 64-bit integer.
    # Python ints are arbitrary precision, but small ints are optimized.
    # 5e10 is slightly above 2^32, but below 2^64.
    # Doing mod once per u per k is better.
    # So: s = sum(sum_dp[...]) then s %= MOD.
    # This reduces modulo operations by factor of M.
    # This should help.
    
    # Let's code with this optimization.
    
    # One more thing: if M=0, handle gracefully.
    
    # Mapping:
    # U = sorted(list(set(x for x,y in extra_edges)))
    # u_to_id = {u: i for i, u in enumerate(U)}
    # R = len(U)
    # edge_list = [(u_to_id[x], y) for x,y in extra_edges]
    # sum_dp = [[0]*N for _ in range(R)] -> Too much memory? R*N = 50*2e5 = 1e7 ints. 40MB. OK.
    # But creating list of lists in Python is slow?
    # Use 1D array: sum_dp = [0] * (R * N)
    # Access: sum_dp[x_idx * N + rem]
    
    # Base case k=0:
    # dp[0][1] = 1 if 1 in U else 0.
    # If 1 in U:
    #   idx = u_to_id[1]
    #   sum_dp[idx * N + 0] = 1
    #   S_0 = out_degree[1] * 1
    # Else S_0 = 0.
    # total_ans = 1 + S_0
    
    # Loop k=1..K:
    #   current_S = 0
    #   For each u in U (iterate by id):
    #      u_val = U[i]
    #      base = 1 if u_val == (k % N) + 1 else 0
    #      w = (k - 1 - u_val) % N
    #      s = 0
    #      for (x_idx, y) in edge_list:
    #          pos = x_idx * N + (w + y) % N  # (w+y) might be >= N, so % N needed.
    #          # Optimization: if w+y >= N, subtract N instead of mod?
    #          # w in [0, N-1], y in [1, N]. w+y in [1, 2N-1].
    #          # idx = w+y; if idx >= N: idx -= N
    #          s += sum_dp[pos]
    #      val = (base + s) % MOD
    #      dp_current[i] = val
    #      
    #      # Accumulate S
    #      # We need out_degree for u_val. Precompute out_deg array for U ids.
    #      current_S = (current_S + val * out_deg[i]) % MOD
    #
    #   # Update sum_dp
    #   rem_k = k % N
    #   for i in range(R):
    #       if dp_current[i] != 0:
    #           sum_dp[i * N + rem_k] = (sum_dp[i * N + rem_k] + dp_current[i]) % MOD
    #
    #   total_ans = (total_ans + current_S) % MOD
    
    # Print total_ans.

    # Let's double check the logic for "base".
    # base[k][u] = 1 if u == (k % N) + 1 else 0.
    # Example N=6, k=1. u should be 2. (1%6)+1 = 2. Correct.
    # k=6. u should be 1. (6%6)+1 = 1. Correct.
    # k=0. u=1. (0%6)+1=1. Correct.
    
    # One detail: (w+y) % N.
    # w = (k-1-u)%N.
    # We need (k-1-u+y)%N.
    # w+y can be up to 2N-2.
    # So if w+y >= N, subtract N.
    
    # Constraints: N up to 2e5.
    # Memory: 50 * 200000 * 4 bytes = 40MB. Fine.
    # Time: 2e5 * 50 * 50 = 5e8 ops.
    # With PyPy, simple additions and array accesses, this might take 1-2s.
    # We must ensure no heavy operations inside the loop.
    
    # Precomputing out_deg for U ids.
    # out_deg[i] = count of edges starting from U[i].
    
    # Let's write the code.
    
    pass

def main():
    import sys

    # Increase recursion depth just in case
    sys.setrecursionlimit(2000)

    input = sys.stdin.read
    data = input().split()
    if not data:
        return
    
    iterator = iter(data)
    N = int(next(iterator))
    M = int(next(iterator))
    K = int(next(iterator))
    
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
    
    # Identify sources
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
    sum_dp = [0] * (R * N)
    
    # dp_current for current k
    dp_current = [0] * R
    
    total_ans = 1  # Base case: path with 0 extra edges
    
    # Handle k=0
    # dp[0][1] = 1 if 1 in U else 0
    if 1 in u_to_id:
        idx1 = u_to_id[1]
        # rem = 0 % N = 0
        sum_dp[idx1 * N + 0] = 1
        # Add to total_ans: S[0] = sum dp[0][x] * out_deg[x]
        # Only x=1 has dp[0][x]=1
        s0 = out_deg[idx1]
        total_ans = (total_ans + s0) % MOD
    
    # Precompute U values for fast access
    U_vals = U
    
    # Main loop
    for k in range(1, K + 1):
        current_S = 0
        k_mod_N = k % N
        target_base = k_mod_N + 1
        
        # Precompute w_base = (k - 1) % N ?
        # w = (k - 1 - u) % N
        # We can compute w for each u.
        
        for i in range(R):
            u_val = U_vals[i]
            
            # Base contribution
            if u_val == target_base:
                val = 1
            else:
                val = 0
            
            # Sum contributions from edges
            # w = (k - 1 - u_val) % N
            # To avoid negative modulo issues in some languages, but Python % is fine.
            # Optimize: w = (k - 1 - u_val) % N
            # Since k-1 can be large, but we only need mod N.
            # w = ( (k-1)%N - u_val%N ) % N
            # Let k_minus_1_mod = (k-1) % N
            # w = (k_minus_1_mod - u_val) % N  (u_val is 1..N, so u_val%N is u_val if u_val<N else 0)
            # Actually u_val in 1..N.
            # u_mod = u_val % N
            # w = (k_minus_1_mod - u_mod) % N
            
            # Let's just do direct mod, it's fast enough.
            w = (k - 1 - u_val) % N
            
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
                current_S = (current_S
