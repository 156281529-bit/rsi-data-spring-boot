import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    if not data:
        return
    
    iterator = iter(data)
    N = int(next(iterator))
    M = int(next(iterator))
    K = int(next(iterator))
    
    A = []
    for _ in range(N):
        A.append(int(next(iterator)))
    
    MOD = 998244353
    L = 1 << 20
    
    # Precompute binomial coefficient sums modulo M
    # A[s][r] = sum_{i ≡ r (mod M)} C(s, i)
    # B[d][r] = sum_{k ≡ r (mod M)} C(d, k) * (-1)^k
    
    # Initialize DP tables
    # We only need the current row to compute the next, but we need to store all rows for later lookup
    # Since N up to 2e5 and M up to 100, storing all is 2e7 integers, which is ~80MB, acceptable.
    
    A_dp = [[0] * M for _ in range(N + 1)]
    B_dp = [[0] * M for _ in range(N + 1)]
    
    A_dp[0][0] = 1
    B_dp[0][0] = 1
    
    for i in range(1, N + 1):
        prev_A = A_dp[i-1]
        curr_A = A_dp[i]
        prev_B = B_dp[i-1]
        curr_B = B_dp[i]
        
        for r in range(M):
            # A[i][r] = A[i-1][r] + A[i-1][(r-1)%M]
            idx = (r - 1) % M
            val_A = prev_A[r] + prev_A[idx]
            if val_A >= MOD:
                val_A -= MOD
            curr_A[r] = val_A
            
            # B[i][r] = B[i-1][r] - B[i-1][(r-1)%M]
            val_B = prev_B[r] - prev_B[idx]
            if val_B < 0:
                val_B += MOD
            curr_B[r] = val_B

    # Frequency array
    freq = [0] * L
    for x in A:
        freq[x] += 1
    
    # FWHT for T[k] = sum_x freq[x] * (-1)^{popcount(k & x)}
    def fwht(arr):
        n = len(arr)
        h = 1
        while h < n:
            for i in range(0, n, h * 2):
                for j in range(i, i + h):
                    x = arr[j]
                    y = arr[j + h]
                    arr[j] = (x + y) % MOD
                    arr[j + h] = (x - y) % MOD
            h *= 2
    
    # Compute T = FWHT(freq)
    # Note: The standard FWHT computes sum x * (-1)^{popcount}, but values can be negative.
    # We work modulo MOD, so negative values are represented as MOD - val.
    # However, T[k] represents the actual integer sum (S_k - D_k), which is between -N and N.
    # The FWHT modulo MOD gives us (S_k - D_k) mod MOD.
    # Since |S_k - D_k| <= N < MOD, we can recover the signed integer.
    
    T_arr = freq[:]
    fwht(T_arr)
    
    # Recover signed integers for T[k]
    T_signed = []
    for val in T_arr:
        if val > N:
            val -= MOD
        T_signed.append(val)
    
    # Compute f(x) = x^K mod MOD
    f = [pow(x, K, MOD) for x in range(L)]
    
    # Compute F = FWHT(f)
    # F[k] = sum_x x^K * (-1)^{popcount(k & x)} mod MOD
    fwht(f)
    F_arr = f  # Now F_arr[k] is G(k)
    
    # Group F[k] by T_signed[k]
    # T_signed[k] ranges from -N to N
    # Use an array with offset N
    sum_G = [0] * (2 * N + 1)
    offset = N
    
    for k in range(L):
        t_val = T_signed[k]
        idx = t_val + offset
        sum_G[idx] = (sum_G[idx] + F_arr[k]) % MOD
    
    # Calculate total sum
    total = 0
    
    # Iterate over possible t values
    # t must have same parity as N, and |t| <= N
    # But we can just iterate over the range where sum_G is non-zero or simply all possible t
    # To be safe and simple, iterate t from -N to N
    for t in range(-N, N + 1):
        idx = t + offset
        if sum_G[idx] == 0:
            continue
        
        # Check parity
        if (N + t) % 2 != 0:
            continue
            
        S = (N + t) // 2
        D = (N - t) // 2
        
        if S < 0 or D < 0 or S > N or D > N:
            continue
        
        # Compute h(t) = sum_{r=0}^{M-1} B[D][r] * A[S][(-r) % M]
        h_t = 0
        row_B = B_dp[D]
        row_A = A_dp[S]
        
        for r in range(M):
            if row_B[r] == 0:
                continue
            idx_A = (-r) % M
            term = (row_B[r] * row_A[idx_A]) % MOD
            h_t = (h_t + term) % MOD
        
        if h_t != 0:
            total = (total + h_t * sum_G[idx]) % MOD
    
    # Multiply by inverse of 2^20
    inv_L = pow(L, MOD - 2, MOD)
    total = (total * inv_L) % MOD
    
    # Subtract empty set contribution if necessary
    # Empty set: XOR=0, length=0. 0 % M == 0. Score = 0^K.
    # If K=0, 0^0=1. If K>0, 0^K=0.
    # Our calculation includes the empty set.
    if K == 0:
        total = (total - 1 + MOD) % MOD
    
    print(total)

if __name__ == '__main__':
    solve()
