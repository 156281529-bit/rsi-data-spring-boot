import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N = int(next(iterator))
    W = int(next(iterator))
    
    # Store blocks: (x, y, original_index)
    blocks = []
    for i in range(N):
        x = int(next(iterator))
        y = int(next(iterator))
        blocks.append((x, y, i + 1))
    
    Q = int(next(iterator))
    queries = []
    for j in range(Q):
        t = int(next(iterator))
        a = int(next(iterator))
        queries.append((t, a, j))
    
    # Group blocks by column
    # cols[x] will be a list of (y, original_index)
    cols = [[] for _ in range(W + 1)]
    for x, y, idx in blocks:
        cols[x].append((y, idx))
    
    # Sort each column by height (ascending)
    for x in range(1, W + 1):
        cols[x].sort(key=lambda p: p[0])
    
    # Determine M = minimum number of blocks in any column
    # Only columns with at least 1 block matter? Actually, if a column has 0 blocks, 
    # then no removal can ever happen (since bottom row can never be full).
    # But constraints say N >= 1, W <= N, and blocks are placed. 
    # However, it's possible some columns have 0 blocks initially.
    # If any column has 0 blocks, then M = 0, meaning no removals ever happen.
    
    min_count = float('inf')
    for x in range(1, W + 1):
        if len(cols[x]) < min_count:
            min_count = len(cols[x])
    
    M = min_count if min_count != float('inf') else 0
    
    # Precompute T[k] for k from 1 to M
    # T[k] = max over all columns x of (y_{x, k-1} + k - 1)
    # where y_{x, k-1} is the initial y of the (k-1)-th block (0-indexed) in column x.
    T_removal = [0] * (M + 1)  # 1-indexed: T_removal[k] for k in 1..M
    
    if M > 0:
        for k in range(1, M + 1):
            max_val = 0
            for x in range(1, W + 1):
                # Since M is the min count, every column has at least M blocks, so k-1 < len(cols[x])
                y_val = cols[x][k-1][0]
                val = y_val + k - 1
                if val > max_val:
                    max_val = val
            T_removal[k] = max_val
    
    # For each block, compute its removal time
    # removal_time[i] = T_removal[r+1] if r < M, else infinity
    # where r is the rank (0-indexed) of the block in its column.
    
    removal_time = [float('inf')] * (N + 1)  # 1-indexed by original index
    
    for x in range(1, W + 1):
        for r, (y, idx) in enumerate(cols[x]):
            if r < M:
                removal_time[idx] = T_removal[r + 1]
            else:
                removal_time[idx] = float('inf')
    
    # Process queries
    results = [None] * Q
    for t, a, q_idx in queries:
        rt = removal_time[a]
        # Block exists at time t+0.5 if it has not been removed by the beginning of time t+1?
        # Removal happens at the beginning of time R = removal_time.
        # So at time R-0.5, block exists. At time R+0.5, block does not exist.
        # Query: exists at time t+0.5.
        # If t+0.5 < R  => t < R - 0.5 => since t and R are integers, t <= R-1.
        # Equivalently: if t < R, then exists? 
        #   If t = R-1: t+0.5 = R-0.5 < R -> exists.
        #   If t = R: t+0.5 = R+0.5 > R -> does not exist (removed at beginning of R).
        # So condition: t < R.
        
        if t < rt:
            results[q_idx] = "Yes"
        else:
            results[q_idx] = "No"
    
    for res in results:
        print(res)

if __name__ == '__main__':
    solve()
