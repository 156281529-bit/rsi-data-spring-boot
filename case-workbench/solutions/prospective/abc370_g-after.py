import sys

# Increase recursion depth for deep DFS
sys.setrecursionlimit(200000)

def solve():
    # Read input
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    N = int(input_data[0])
    M = int(input_data[1])
    
    MOD = 998244353
    
    # Precompute factorials and inverse factorials for combinations
    MAX_M = M + 5
    fact = [1] * MAX_M
    inv_fact = [1] * MAX_M
    
    for i in range(1, MAX_M):
        fact[i] = (fact[i-1] * i) % MOD
        
    inv_fact[MAX_M-1] = pow(fact[MAX_M-1], MOD - 2, MOD)
    for i in range(MAX_M-2, -1, -1):
        inv_fact[i] = (inv_fact[i+1] * (i+1)) % MOD
        
    def nCr_mod(n, r):
        if r < 0 or r > n:
            return 0
        num = fact[n]
        den = (inv_fact[r] * inv_fact[n-r]) % MOD
        return (num * den) % MOD

    # Precompute small primes up to sqrt(N)
    R = int(N**0.5) + 2
    is_prime = [True] * (R + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(R**0.5)+1):
        if is_prime[i]:
            for j in range(i*i, R+1, i):
                is_prime[j] = False
    primes = [i for i, b in enumerate(is_prime) if b]
    num_primes = len(primes)
    
    # Precompute small prime counts for residues
    pi_small_arr = [0] * (R + 1)
    pi2_small_arr = [0] * (R + 1)
    cnt = 0
    cnt2 = 0
    for i in range(R + 1):
        if is_prime[i]:
            cnt += 1
            if i % 3 == 2:
                cnt2 += 1
        pi_small_arr[i] = cnt
        pi2_small_arr[i] = cnt2

    # Prepare values for DP (Lucy Hedgehog / Meissel-Lehmer style)
    # We need values v = floor(N / i)
    vals = []
    i = 1
    while i <= N:
        vals.append(i)
        nxt = N // (N // i) + 1
        i = nxt
    
    # Map value to index
    val_to_idx = {v: i for i, v in enumerate(vals)}
    L = len(vals)
    
    # Initialize DP arrays
    # tot[v] = count of numbers in [1, v] with no prime factor <= current_p (initially all)
    # But we start with "all numbers >= 1". The standard algorithm usually starts with phi(v, 0) = v - 1 (excluding 1)
    # or phi(v, 0) = v (including 1). Let's use including 1 for easier residue tracking.
    # However, the recurrence subtracts multiples.
    # Let's stick to: dp[v] = count of integers in [1, v] that have no prime factor < p_current.
    # Initially p_current = 2 (so no prime factor < 2, which is all integers).
    # So init: tot[v] = v.
    # r1[v] = count of n in [1, v] with n % 3 == 1.
    # r2[v] = count of n in [1, v] with n % 3 == 2.
    
    tot = [0] * L
    r1 = [0] * L
    r2 = [0] * L
    
    for i, v in enumerate(vals):
        tot[i] = v
        r1[i] = (v + 2) // 3
        r2[i] = (v + 1) // 3
        
    # Sieve
    # We iterate p in primes.
    # We stop when p * p > N.
    limit_p = int(N**0.5) + 1
    
    for p in primes:
        if p > limit_p:
            break
        
        p2 = p * p
        if p2 > N:
            break
            
        # Find index of p2 in vals. We need to update v where v >= p2.
        # Since vals is sorted, we can find the start index.
        # We need the smallest v in vals such that v >= p2.
        # Binary search or just iterate from the end?
        # vals is increasing. We can use bisect.
        import bisect
        start_idx = bisect.bisect_left(vals, p2)
        
        # Precompute values for p-1
        idx_p_minus_1 = val_to_idx[p-1]
        tot_p_minus_1 = tot[idx_p_minus_1]
        r1_p_minus_1 = r1[idx_p_minus_1]
        r2_p_minus_1 = r2[idx_p_minus_1]
        
        p_mod_3 = p % 3
        
        for i in range(start_idx, L):
            v = vals[i]
            v_div_p = v // p
            idx_v_div_p = val_to_idx[v_div_p]
            
            sub_tot = tot[idx_v_div_p] - tot_p_minus_1
            sub_r1 = r1[idx_v_div_p] - r1_p_minus_1
            sub_r2 = r2[idx_v_div_p] - r2_p_minus_1
            
            if sub_tot == 0:
                continue
                
            tot[i] -= sub_tot
            
            if p_mod_3 == 1:
                r1[i] -= sub_r1
                r2[i] -= sub_r2
            elif p_mod_3 == 2:
                r1[i] -= sub_r2
                r2[i] -= sub_r1
            # if p_mod_3 == 0 (p=3), then multiples are 0 mod 3, so r1, r2 unchanged.
            # But p=3 is handled here. p%3==0.
            # Correct.

    # Helper to get pi(v) and pi2(v)
    def get_pi(v):
        if v <= R:
            return pi_small_arr[v]
        idx = val_to_idx[v]
        # tot[idx] includes 1 and primes > R (and composites with factors > R? No, sieve went up to sqrt(N))
        # After sieving up to sqrt(N), tot[v] contains 1 and all primes in (R, v].
        # So count of primes in (R, v] is tot[idx] - 1.
        # Total primes = (tot[idx] - 1) + pi_small_arr[R]
        return (tot[idx] - 1) + pi_small_arr[R]

    def get_pi2(v):
        if v <= R:
            return pi2_small_arr[v]
        idx = val_to_idx[v]
        # r2[idx] contains primes in (R, v] with p%3==2. (1 is not 2 mod 3)
        # So count is r2[idx] + pi2_small_arr[R]
        return r2[idx] + pi2_small_arr[R]

    # Constants for G and H on primes
    # G(p) = M
    # H(p) = M if p%3 != 2 else 0
    
    # We need to compute S_G = Sum_{n=1}^N G(n) and S_H = Sum_{n=1}^N H(n)
    # Using DFS over prime factors.
    
    # Cache for DFS? The state is (limit, min_prime_idx).
    # limit takes values from vals. min_prime_idx up to num_primes.
    # But we only recurse with min_prime_idx increasing.
    # And limit decreases.
    # Given the constraints and structure, simple recursion with memoization might work,
    # but the number of states could be large.
    # However, note that for large min_prime_idx, the limit becomes small quickly.
    # Also, we only need to sum over primes > R using the closed form.
    
    # Let's define the recursive function.
    # We compute Sum_{n <= limit, min_prime_factor(n) >= primes[idx]} F(n)
    # F is either G or H.
    # We pass a function `get_F_pe` that returns F(p^e).
    
    # To avoid recomputing, we can memoize.
    from functools import lru_cache

    # We will run two separate DFS passes, one for G and one for H.
    
    def dfs_sum(limit, idx, get_F_pe):
        # Returns sum of F(n) for n <= limit, with all prime factors >= primes[idx]
        # Base case: if limit == 0, return 0.
        if limit == 0:
            return 0
        
        # Start with 1 (the empty product)
        res = 1 # F(1) = 1 for both G and H
        
        # Iterate over primes starting from idx
        # We split into small primes (in `primes` list) and large primes (> R)
        
        # Small primes
        for i in range(idx, num_primes):
            p = primes[i]
            if p > limit:
                break
            
            pe = p
            e = 1
            while pe <= limit:
                f_val = get_F_pe(p, e)
                if f_val == 0:
                    pe *= p
                    e += 1
                    continue
                
                # Recurse for the rest of the number, with prime factors > p (so index i+1)
                # Wait, the condition is "min prime factor >= p".
                # If we fix the smallest prime factor to be p (with exponent e),
                # then the remaining part m = n / p^e must have min prime factor >= p?
                # No, if we allow m to have factor p, we would double count exponents.
                # Standard decomposition: n = p^e * m, where m has no prime factor < p.
                # But if m has factor p, then total exponent is > e.
                # So we must enforce that m has prime factors > p (strictly greater) to avoid overlap?
                # OR, we enforce that we pick the exponent of the smallest prime factor.
                # Yes: iterate p as the smallest prime factor.
                # Then m must have prime factors >= p? No, > p?
                # If m has factor p, then p is still the smallest, but we would have counted it in a higher e loop.
                # So to partition uniquely:
                #   n = p^e * m, where p is the smallest prime factor of n, and p does not divide m.
                #   This means m has prime factors > p.
                # So recursive call should be with index i+1.
                
                term = (f_val * dfs_sum(limit // pe, i + 1, get_F_pe)) % MOD
                res = (res + term) % MOD
                
                pe *= p
                e += 1
        
        # Large primes: primes > R.
        # These can only appear with exponent 1 because p > R >= sqrt(N) => p^2 > N >= limit.
        # So we only consider e=1.
        # The smallest prime factor is p > R.
        # The remaining part m must have prime factors > p.
        # But if p > sqrt(N), then m <= limit/p < sqrt(N) < p.
        # So m cannot have any prime factor >= p unless m=1.
        # Thus, for large primes, we only have n = p (m=1).
        # So we add sum_{p in (max(R, primes[idx-1]), limit]} F(p).
        # Note: primes[idx] might be <= R. We need to start from max(R+1, ...).
        # Actually, the loop above covers all primes in `primes` list (which are <= R).
        # So after the loop, we consider primes > R.
        # But we must ensure we don't double count. The loop goes up to num_primes.
        # primes[num_primes-1] is the largest prime <= R.
        # So after the loop, we consider primes > R.
        # The lower bound for p is max(R + 1, ???).
        # Actually, the condition "min prime factor >= primes[idx]"
        # If idx == num_primes, then we are looking for primes >= (next prime after R).
        # So lower bound is R+1 (effectively).
        # Upper bound is limit.
        
        low = R + 1
        if idx < num_primes:
            # We already iterated primes up to R.
            # But wait, if idx < num_primes, the loop ran.
            # After the loop, we are done with small primes.
            # Now handle large primes.
            # The smallest prime factor must be > R.
            # So p starts from R+1.
            pass
        
        if limit >= low:
            # We need sum of F(p) for p in [low, limit]
            # F(p) for G is M.
            # F(p) for H is M if p%3!=2 else 0.
            
            count_primes = get_pi(limit) - get_pi(low - 1)
            
            if get_F_pe == get_G_pe:
                term = (count_primes * M) % MOD
                res = (res + term) % MOD
            else:
                # For H: sum M * [p%3 != 2]
                # = M * (count_primes - count(p%3==2))
                count_pi2 = get_pi2(limit) - get_pi2(low - 1)
                count_good = (count_primes - count_pi2) % MOD
                term = (count_good * M) % MOD
                res = (res + term) % MOD
                
        return res

    def get_G_pe(p, e):
        # G(p^e) = C(e + M - 1, M - 1)
        return nCr_mod(e + M - 1, M - 1)

    def get_H_pe(p, e):
        # H(p^e) = [sigma(p^e) % 3 != 0] * C(e + M - 1, M - 1)
        # sigma(p^e) = 1 + p + ... + p^e
        # If p % 3 == 0: p=3. sigma = 1+3+... = 1 mod 3?
        #   1 + 0 + ... = 1. So 1 != 0. Always good.
        # If p % 3 == 1: sigma = e+1 mod 3. Good if (e+1)%3 != 0.
        # If p % 3 == 2: 
        #   terms: 1, 2, 1, 2...
        #   sum: if e is odd (even number of terms? no, e+1 terms)
        #   e=0: 1 (1)
        #   e=1: 1+2=0 (bad)
        #   e=2: 1+2+1=1 (good)
        #   e=3: 1+2+1+2=0 (bad)
        #   So bad if e is odd. Good if e is even.
        
        comb = nCr_mod(e + M - 1, M - 1)
        if comb == 0:
            return 0
            
        p_mod = p % 3
        if p_mod == 0:
            return comb
        elif p_mod == 1:
            if (e + 1) % 3 == 0:
                return 0
            return comb
        else: # p_mod == 2
            if e % 2 == 1:
                return 0
            return comb

    # Compute S_G and S_H
    # Use memoization for the DFS to avoid repeated states?
    # The state is (limit, idx). limit is from vals, idx up to num_primes.
    # Number of states: len(vals) * num_primes ~ 2e5 * 1e4 = 2e9. Too big.
    # But notice that for a fixed limit, idx only goes up to such that primes[idx] <= limit.
    # And for large idx, limit is small.
    # Actually, the standard approach for this summation doesn't require full memoization if implemented carefully,
    # but with N=10^10, we might need it.
    # However, observe that `dfs_sum(limit, idx)` only depends on `limit` and `idx`.
    # But `limit` reduces quickly.
    # Maybe we don't need memoization if the branching factor is small?
    # The number of valid (limit, idx) pairs visited is not that large because limit drops fast.
    # Let's try without explicit memoization first, but use a cache for the function.
    # Since `get_F_pe` changes, we can't share cache between G and H easily unless we parameterize.
    # But we can run them separately.
    
    # To optimize, we can clear cache between runs or use different functions.
    # Given the constraints and Python speed, we should be careful.
    # Let's use a dictionary for memoization manually.
    
    memo_G = {}
    def dfs_G(limit, idx):
        if limit == 0:
            return 0
        state = (limit, idx)
        if state in memo_G:
            return memo_G[state]
        
        res = 1
        for i in range(idx, num_primes):
            p = primes[i]
            if p > limit:
                break
            pe = p
            e = 1
            while pe <= limit:
                f_val = get_G_pe(p, e)
                if f_val != 0:
                    term = (f_val * dfs_G(limit // pe, i + 1)) % MOD
                    res = (res + term) % MOD
                pe *= p
                e += 1
        
        low = R + 1
        if limit >= low:
            count_primes = get_pi(limit) - get_pi(low - 1)
            term = (count_primes * M) % MOD
            res = (res + term) % MOD
            
        memo_G[state] = res
        return res

    memo_H = {}
    def dfs_H(limit, idx):
        if limit == 0:
            return 0
        state = (limit, idx)
        if state in memo_H:
            return memo_H[state]
        
        res = 1
        for i in range(idx, num_primes):
            p = primes[i]
            if p > limit:
                break
            pe = p
            e = 1
            while pe <= limit:
                f_val = get_H_pe(p, e)
                if f_val != 0:
                    term = (f_val * dfs_H(limit // pe, i + 1)) % MOD
                    res = (res + term) % MOD
                pe *= p
                e += 1
        
        low = R + 1
        if limit >= low:
            count_primes = get_pi(limit) - get_pi(low - 1)
            count_pi2 = get_pi2(limit) - get_pi2(low - 1)
            count_good = (count_primes - count_pi2) % MOD
            term = (count_good * M) % MOD
            res = (res + term) % MOD
            
        memo_H[state] = res
        return res

    S_G = dfs_G(N, 0)
    S_H = dfs_H(N, 0)
    
    ans = (S_G - S_H) % MOD
    print(ans)

solve()
