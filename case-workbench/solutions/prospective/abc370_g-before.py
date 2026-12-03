```python
import sys

# Set recursion depth just in case, though we will use iterative approaches where possible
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

    # Function to count sequences of length M with product <= X
    # This is equivalent to finding the number of solutions to a1 * a2 * ... * aM <= X
    # We can rewrite this as summing over k from 1 to X of (number of ways product is exactly k)
    # But a better approach for large X and fixed M is using the combinatorial identity:
    # The number of sequences of length M with product <= X is sum_{k=1}^{X} d_M(k) ? No.
    # Actually, the number of sequences (a1, ..., aM) such that product <= X is:
    # Sum_{a1=1}^{X} Sum_{a2=1}^{floor(X/a1)} ... Sum_{aM=1}^{floor(X/(a1...aM-1))} 1
    # This is known to be sum_{k=1}^{X} C(floor(X/k) + M - 1, M - 1) ??? No, that's not right.
    
    # Let's re-evaluate.
    # We need the number of tuples (a1, ..., aM) such that P = prod(ai) <= X.
    # This is a classic problem. The count is sum_{k=1}^{X} f(k, M) where f(k, M) is number of tuples with product k.
    # However, calculating f(k, M) for all k up to 10^10 is impossible.
    # Instead, we use the property:
    # Count = sum_{v=1}^{X} (number of tuples with product v)
    # There is a known transformation:
    # The number of sequences of length M with product <= X is equal to:
    # sum_{k=1}^{X} C( floor(X/k) + M - 1, M - 1 ) ? No.
    
    # Let's try small M.
    # M=1: Count = X. Formula: sum_{k=1}^X C(floor(X/k), 0) = sum 1 = X. Correct.
    # M=2: Count = sum_{a=1}^X floor(X/a).
    # Is there a formula sum_{k=1}^X C(floor(X/k) + 1, 1)? = sum (floor(X/k) + 1) = sum floor + X. No.
    
    # Actually, the standard approach for "product <= N" with M variables is difficult for large N.
    # BUT, notice the constraints: N <= 10^10, M <= 10^5.
    # If M is large, the product grows very fast. The maximum value of any element can be N.
    # However, if we have many 1s, the product stays small.
    # Most elements must be 1 if M is large and product <= N.
    # Specifically, if we have k non-1 elements, their product is <= N.
    # Since each non-1 element is >= 2, we have 2^k <= N => k <= log2(N).
    # For N=10^10, log2(N) approx 33.2. So at most ~34 elements are > 1.
    # The rest M-k elements are 1.
    # We can iterate on the number of non-1 elements, say k.
    # Choose which k positions are non-1: C(M, k).
    # Then we need to count sequences of length k with elements >= 2 and product <= N.
    # Let g(k, N) be the number of sequences of length k with elements >= 2 and product <= N.
    # Then answer for a specific bound X is sum_{k=0}^{min(M, 60)} C(M, k) * g(k, X).
    # Note: k=0 corresponds to all 1s, product=1. g(0, X) = 1 if X>=1 else 0.
    
    # How to compute g(k, X)?
    # g(k, X) = number of (a1, ..., ak) with ai >= 2 and prod <= X.
    # We can use DFS/recursion since k is small (~34).
    # State: (current_index, current_product, min_val)
    # To avoid duplicates due to ordering? No, the sequence is ordered in the original problem.
    # Wait, in the decomposition:
    # We chose k specific indices to be non-1. The values assigned to these indices form an ordered sequence.
    # So we need ordered sequences of length k with values >= 2 and product <= X.
    # Let h(k, X) be this count.
    # We can compute h(k, X) by iterating the first element a1 from 2 to X^(1/k).
    # h(k, X) = sum_{a=2}^{floor(X^(1/k))} h(k-1, floor(X/a))
    # Base case: h(0, X) = 1 (empty product is 1, which is <= X since X>=1).
    # Since k is small, we can memoize or just recurse. The branching factor decreases rapidly.
    # Max depth 34. At depth 0, loop up to X. Depth 1, loop up to sqrt(X). Depth 2, cube root...
    # Total states visited is manageable?
    # Let's estimate.
    # k=1: sum_{a=2}^X 1 = X-1. Too big if we iterate.
    # But we only need this for specific X values derived from the divisor sum condition logic later?
    # No, we need to calculate the total count of "good" products.
    
    # Let's step back.
    # We need: Sum_{P=1}^{N} [sigma(P) % 3 == 0] * (number of sequences of length M with product P).
    # Let W(P, M) be the number of sequences of length M with product P.
    # We know W(P, M) is the coefficient of x^P in (sum x^i)^M? No, that's sum.
    # For product, it's related to Dirichlet generating functions, but maybe too complex.
    # Alternatively, W(P, M) is the number of ways to write P as ordered product of M integers.
    # If prime factorization of P is p1^e1 * p2^e2 * ... * pr^er,
    # then W(P, M) = prod_{i=1}^r C(ei + M - 1, M - 1).
    # This is because for each prime factor pi, we distribute ei exponents among M positions.
    # The number of ways to distribute ei identical items into M distinct bins is C(ei+M-1, M-1).
    # Since choices for different primes are independent, we multiply.
    
    # So the problem reduces to:
    # Sum_{P=1}^{N} [sigma(P) % 3 == 0] * prod_{p^e || P} C(e + M - 1, M - 1).
    # This looks like a multiplicative function summation.
    # Let f(P) = [sigma(P) % 3 == 0] * prod_{p^e || P} C(e + M - 1, M - 1).
    # Is f multiplicative?
    # sigma is multiplicative. [sigma(P)%3==0] is NOT multiplicative directly because (A%3==0 or B%3==0) logic doesn't split nicely.
    # Specifically, sigma(A*B) = sigma(A)*sigma(B) if gcd(A,B)=1.
    # sigma(A*B) % 3 == 0 iff (sigma(A)*sigma(B)) % 3 == 0.
    # This happens if sigma(A)%3==0 OR sigma(B)%3==0 (or both).
    # Let condition C(P) be (sigma(P) % 3 == 0).
    # C(A*B) = C(A) OR C(B) (for coprime A, B).
    # Let G(P) = prod_{p^e || P} C(e + M - 1, M - 1). G is multiplicative.
    # We want Sum_{P=1}^N [C(A) OR C(B)] * G(A) * G(B) where P=A*B, gcd(A,B)=1.
    # [C(A) OR C(B)] = 1 - [NOT C(A) AND NOT C(B)].
    # So Sum = Sum_{P=1}^N G(P) - Sum_{P=1}^N [NOT C(P)] * G(P).
    # Let H(P) = [NOT C(P)] * G(P).
    # Since NOT C(A*B) = (NOT C(A)) AND (NOT C(B)) for coprime A, B,
    # H is multiplicative!
    # H(p^e) = [sigma(p^e) % 3 != 0] * C(e + M - 1, M - 1).
    # So we need to calculate S_total = Sum_{P=1}^N G(P) and S_bad = Sum_{P=1}^N H(P).
    # Answer = (S_total - S_bad) % MOD.
    
    # Now the problem is to compute Sum_{n=1}^N F(n) where F is multiplicative and defined on prime powers.
    # N <= 10^10. This suggests a Min_20 sieve or similar technique (like Lucilehce / extended Eratosthenes).
    # Given the constraints and the nature of F, we can use a recursive search over primes (DFS on prime factors).
    # Since N=10^10, the number of primes up to N is large, but we only need primes up to N.
    # However, in the DFS approach for summing multiplicative functions:
    # We iterate over the smallest prime factor p.
    # Sum_{n=1}^N F(n) = 1 + sum_{p <= N} sum_{e>=1, p^e <= N} F(p^e) * Sum_{m=1}^{floor(N/p^e), m has no prime factor < p} F(m).
    # This is the standard way to sum multiplicative functions over ranges.
    # We need a list of primes up to sqrt(N) = 10^5.
    # Primes larger than sqrt(N) can only appear with exponent 1.
    
    # Steps:
    # 1. Sieve primes up to 100000 (sqrt(10^10)).
    # 2. Define function calc_F_sum(limit, min_prime_idx) that returns sum of F(n) for n <= limit where all prime factors >= primes[min_prime_idx].
    # 3. Handle large primes (> sqrt(N)) separately or within the recursion.
    #    If the current remaining limit is large, and we are considering primes > sqrt(original_N),
    #    then any such prime p can only have exponent 1 (since p^2 > N).
    #    So for the part of the sum involving primes > R (where R=sqrt(N)), we can treat them specially.
    #    Actually, the standard recursive formula handles this naturally if we iterate primes correctly.
    #    But iterating all primes up to N is too slow.
    #    Optimization: Split primes into small (<= sqrt(N)) and large (> sqrt(N)).
    #    For large primes p, they can only appear as p^1.
    #    So the contribution of large primes is:
    #    Sum_{p in (R, limit]} F(p) * (Sum of F(m) for m <= limit/p with factors >= p).
    #    Since p > R >= sqrt(N), then limit/p < sqrt(N).
    #    The inner sum is over small numbers, which might have been precomputed or can be handled.
    #    Actually, simpler:
    #    In the recursion, if min_prime_idx covers all precomputed primes (up to R), then the remaining primes are all > R.
    #    For these, only exponent 1 is possible.
    #    So we sum F(p) * S(floor(limit/p), next_prime_after_p) ... but next_prime is infinity effectively for factors.
    #    Wait, if we pick a large prime p, the remaining number m must have factors >= p.
    #    But if p > sqrt(N), then m <= N/p < sqrt(N) < p.
    #    So m cannot have any prime factor >= p unless m=1.
    #    Thus, for large primes, the term is just F(p) * F(1) = F(p).
    #    So we just need to sum F(p) for p in (R, limit].
    #    And also combine with previous small factors.
    
    # Let's refine the DFS function:
    # dfs(limit, idx) returns sum of F(n) for n <= limit, with prime factors >= primes[idx].
    # primes[] contains all primes up to sqrt(N). Let K = len(primes).
    # If idx == K:
    #   We are considering numbers with all prime factors > primes[K-1] (which is >= sqrt(N)).
    #   Such numbers can be:
    #     1 (product of zero primes) -> F(1) = 1.
    #     p (single prime) where p <= limit.
    #     p*q ... but if p > sqrt(N), then p*q > N (if q>=p). So only 1 and single primes.
    #   So result = 1 + sum_{p in (primes[K-1], limit]} F(p).
    #   Note: F(p) depends on the function (G or H).
    #   For G: G(p) = C(1+M-1, M-1) = C(M, M-1) = M.
    #   For H: H(p) = [sigma(p)%3!=0] * M.
    #          sigma(p) = p+1.
    #          p+1 % 3 != 0 <=> p % 3 != 2.
    #          So if p % 3 == 2, H(p) = 0. Else H(p) = M.
    #   So we need to count primes in range (L, R] with certain modulo conditions.
    #   This requires a prime counting function pi(x) and pi(x, mod).
    #   Given N=10^10, we cannot simply iterate primes up to N.
    #   We need Meissel-Lehmer or similar to count primes in ranges?
    #   Or maybe the constraints allow something simpler?
    #   Wait, the "large prime" part sum_{p=A}^{B} F(p) is essentially C * (pi(B) - pi(A)) or C * (pi_special(B) - pi_special(A)).
    #   Calculating pi(10^10) is doable with optimized algorithms (like Lucy Hedgehog's method / combinatorial prime counting) in Python within time limits if implemented efficiently?
    #   Usually competitive programming problems with N=10^10 and 2-3 sec time limit expect O(N^(2/3)) or similar.
    #   Implementing a full prime counting function in Python during a contest is risky/slow.
    #   Is there a simpler way?
    
    # Let's re-read constraints. N=10^10, M=10^5. Time limit usually 2s.
    # Maybe the number of states in the DFS is small enough?
    # The DFS visits states (limit, idx).
    # limit decreases rapidly.
    # However, the base case when idx=K requires summing over primes up to 'limit'.
    # If 'limit' is still large (e.g., 10^10), we are stuck.
    # But note: in the recursion, 'limit' is passed as floor(N / product_of_small_primes).
    # If we have picked at least one small prime, limit becomes smaller.
    # The problematic case is the initial call or paths with no small primes.
    # Initial call: dfs(N, 0).
    # Inside, we iterate p = primes[0], primes[1]...
    # Branch 1: Pick p. New limit = N/p. Recurse.
    # Branch 2: Don't pick any more small primes? No, the structure is:
    #   res = 1 (for number 1)
    #   for i from idx to K-1:
    #       p = primes[i]
    #       if p*p > limit: break (optimization? No, we need to handle large primes separately)
    #       pe = p
    #       while pe <= limit:
    #           term = F(pe) * dfs(limit//pe, i+1)  <-- Note: next prime must be > p, so index i+1? 
    #                   Actually, standard is: factors must be >= p. So we can reuse p?
    #                   No, we are iterating the smallest prime factor.
    #                   So if we pick p^e as the contribution of the smallest prime, the rest must have factors > p.
    #                   So recursive call should be dfs(limit//pe, i+1).
    #           pe *= p
    #   Plus the contribution of numbers whose smallest prime factor is > primes[K-1].
    #   These are 1 and primes p in (primes[K-1], limit].
    #   So we add: sum_{p in (primes[K-1], limit]} F(p).
    
    # The issue remains: computing sum_{p in (A, B]} F(p) for B up to 10^10.
    # F(p) is either M (for G) or M * [p%3 != 2] (for H).
    # So we need:
    #   For G: M * (pi(B) - pi(A))
    #   For H: M * (count primes in (A, B] with p%3 != 2)
    #          = M * ( (pi(B) - pi(A)) - (count primes in (A, B] with p%3 == 2) )
    # We need a function to count primes <= X, and primes <= X with p % 3 == 2.
    # Since X <= 10^10, we can use the "Meissel-Lehmer" algorithm or the simpler "Lucy Hedgehog" (DP on sieving) approach.
    # The Lucy Hedgehog approach (often called `prime_count` in CP) runs in O(X^(3/4)) or O(X^(2/3)) with optimization.
    # For X=10^10, X^(2/3) = 10^(6.66) ~ 4.6e6, which is feasible. X^(3/4) = 10^7.5 ~ 3e7, might be tight in Python.
    # We need an efficient implementation of prime counting.
    
    # Algorithm for pi(n):
    # Let v = [i for i in 0..n] ? No, too big.
    # We only care about values of floor(n/k). There are 2*sqrt(n) such values.
    # Map these values to indices.
    # Use DP: dp[v] = number of primes <= v (initially assuming all numbers >1 are prime, then sieve).
    # Standard algorithm:
    #   Let r = floor(sqrt(n)).
    #   Create arrays for large and small values.
    #   Initialize phi(v, 0) = v - 1 (count of numbers >=2).
    #   Iterate p from 2 to r:
    #       if phi(p, p-1) > phi(p-1, p-1): (i.e., p is prime)
    #           update phi for all v >= p*p.
    # This is O(n^(3/4)). With n=10^10, operations ~ 3*10^7. In Python, this might TLE (1-2 seconds limit).
    # We need the O(n^(2/3)) version or highly optimized O(n^(3/4)).
    # Or maybe we don't need general prime counting?
    # Notice we only need pi(x) for x = floor(N / k).
    # The number of such x is 2*sqrt(N) ~ 200,000.
    # If we can compute pi(x) for all these x efficiently...
    # The DP approach computes all of them together.
    
    # Let's try to implement the O(n^(3/4)) prime counting carefully.
    # We also need pi(x; 3, 2) (primes congruent to 2 mod 3).
    # We can run the same sieve logic but track counts modulo 3?
    # Actually, the sieve logic subtracts multiples of p.
    # phi(v, p) = phi(v, p-1) - (phi(v//p, p-1) - phi(p-1, p-1))
    # This counts numbers with no prime factors <= p.
    # To get specific residue classes, we might need to maintain separate counts?
    # Alternatively, since we only care about p % 3, and 3 is small.
    # Maybe we can just count total primes and subtract those with p%3==2?
    # Counting primes with p%3==2:
    # Similar DP state: dp[v][rem] = count of numbers <= v with no prime factor <= current_p and number % 3 == rem?
    # No, the property "no prime factor <= p" is about the number itself, not its residue.
    # But we want to count primes q such that q % 3 == 2.
    # The standard phi function counts integers. When the sieve finishes (p > sqrt(v)), the remaining numbers are primes.
    # So at the end, for a given v, the count of primes in (p, v] is phi(v, p) - phi(p, p).
    # Among these primes, how many are 2 mod 3?
    # We cannot easily distinguish residues in the standard phi DP.
    # However, we can run two DPs:
    #   dp1[v] = count of numbers <= v with no prime factor <= p (standard)
    #   dp2[v] = count of numbers <= v with no prime factor <= p AND number % 3 == 2 ??
    #   This doesn't work because composite numbers also have residues.
    #   But wait, we only care about the final result being primes.
    #   During the sieve, we remove composites.
    #   Maybe we can maintain counts of numbers coprime to 2,3,...p and track their distribution mod 3?
    #   Since we only care about modulus 3, and 3 is one of the primes we sieve with.
    #   Once we sieve with 3, all remaining numbers are not divisible by 3.
    #   So they are either 1 or 2 mod 3.
    #   So after p=3, we can maintain two counts: count_1 and count_2.
    #   Transition: when sieving with p (p > 3):
    #     We remove multiples of p.
    #     Multiples of p are k*p.
    #     If p % 3 == 1: then k*p % 3 == k % 3.
    #       So we remove count_1[k] from count_1[target] and count_2[k] from count_2[target]?
    #       Actually, the recurrence is:
    #       new_dp[v] = old_dp[v] - (old_dp[v//p] - old_dp[p-1])
    #       We need to split this into residue classes.
    #       Let S_r(v) be count of numbers <= v, coprime to primes <= p, with value % 3 == r.
    #       When removing multiples of p:
    #         We subtract numbers of form m*p where m has no prime factor < p.
    #         Also m >= p (to avoid double counting? Standard sieve logic handles this).
    #         Actually, the term subtracted is count of m in [p, v//p] with no prime factor < p.
    #         We need the distribution of m*p mod 3.
    #         (m*p) % 3 = (m%3 * p%3) % 3.
    #         So if p%3 == 1:
    #           subtract S_1(v//p) - S_1(p-1) from S_1(v)
    #           subtract S_2(v//p) - S_2(p-1) from S_2(v)
    #         If p%3 == 2:
    #           m%3=1 -> m*p%3=2. Subtract from S_2.
    #           m%3=2 -> m*p%3=1. Subtract from S_1.
    #   So we can maintain two arrays (or one array of pairs) for residues 1 and 2.
    #   Base case: before any sieving (or after 2?), we initialize.
    #   Actually, start with all numbers.
    #   Handle p=2: remove evens. Remaining are odds (1, 3, 5, ...).
    #     Residues mod 3: 1, 0, 2, 1, 0, 2...
    #   Handle p=3: remove multiples of 3. Remaining are coprime to 6.
    #     Residues mod 3: 1, 2, 1, 2... (no 0).
    #   Then proceed for p >= 5.
    #   This seems feasible. Complexity is same as standard prime counting.
    
    # Implementation details for Prime Counting with Modulo 3:
    #   We need pi(x) and pi_2(x) = count of primes <= x with p%3==2.
    #   Steps:
    #     1. Identify all values v = floor(N/i) for i=1..N. Store in sorted list `vals`. Map val->index.
    #     2. Initialize arrays:
    #        cnt1[v] = count of numbers <= v that are odd and not div by 3? 
    #        Actually, let's start from scratch.
    #        Initialize for all v: 
    #          total[v] = v - 1 (remove 1)
    #          rem1[v] = count of n in [2, v] with n%3==1
    #          rem2[v] = count of n in [2, v] with n%3==2
    #        How to compute initial rem1, rem2?
    #          Count of n in [1, v] with n%3==1 is (v+2)//3. Exclude 1 if 1%3==1 (yes). So (v+2)//3 - 1.
    #          Count of n in [1, v] with n%3==2 is (v+1)//3.
    #          Wait, we should include 1 initially? The standard algorithm starts with "all numbers >=2".
    #          Let's stick to "numbers >=2".
    #          rem1_init = (v+2)//3 - 1  (since 1 is 1 mod 3, and we start from 2)
    #          rem2_init = (v+1)//3
    #     3. Sieve with p=2:
    #          Remove even numbers.
    #          Even numbers are 2*k.
    #          We subtract count of even numbers in [2, v].
    #          Actually, standard algorithm:
    #          phi(v, 0) = v-1.
    #          For p=2:
    #             phi(v, 1) = phi(v, 0) - (phi(v//2, 0) - phi(1, 0))
    #             phi(1, 0) = 0.
    #          So phi(v, 1) = (v-1) - (v//2 - 0) = v - 1 - v//2 = ceil(v/2) - 1?
    #          Basically count of odds >=2.
    #          Similarly for residues:
    #          We want to keep only numbers not divisible by 2.
    #          So we remove n where n%2==0.
    #          n=2k. n%3 = (2k)%3.
    #          If k%3==1 -> n%3=2. If k%3==2 -> n%3=1. If k%3==0 -> n%3=0.
    #          We need to subtract counts of k in [1, v//2] (but k>=1, and n>=2 so k>=1).
    #          But our state tracks numbers >=2.
    #          The term subtracted is count of k in [1, v//2] such that 2k >= 2 (always true for k>=1).
    #          But we must ensure we don't subtract 1 if it was included?
    #          Our initialization excluded 1.
    #          So we subtract counts of k in [1, v//2].
    #          Wait, the standard recurrence uses phi(v//p, p-1) - phi(p-1, p-1).
    #          Here p=2, p-1=1. phi(1, 0)=0.
    #          So we subtract phi(v//2, 0). But phi includes 1?
    #          Standard: phi(x, 0) = x-1 (counts 2..x).
    #          So phi(v//2, 0) counts 2..v//2.
    #          But multiples of 2 are 2*1, 2*2, ... 2*(v//2).
    #          2*1=2 is included. 2*k for k>=2 are composites.
    #          The term (phi(v//p) - phi(p-1)) represents count of k in [p, v//p] with no prime factor < p.
    #          For p=2, range [2, v//2].
    #          So we subtract k in [2, v//2].
    #          What about k=1? 2*1=2. 2 is prime, we should NOT remove it yet?
    #          Actually, the standard algorithm removes composites. Primes are kept until the end?
    #          No, phi(x, a) counts numbers <= x with no prime factor <= p_a.
    #          So after p=2, phi counts numbers with no factor <=2, i.e., odd numbers.
    #          2 is removed.
    #          So we subtract k=1 as well?
    #          The formula phi(v//p) - phi(p-1) with p=2: phi(v//2) - phi(1).
    #          phi(1)=0. phi(v//2) counts 2..v//2.
    #          So k=1 is NOT subtracted?
    #          But 2*1=2 should be removed (since 2 has factor 2).
    #          Ah, the definition: phi(x, a) is count of numbers in [1, x] with no prime factor <= p_a?
    #          Usually defined as [1, x]. Then phi(x, 0) = x.
    #          Then subtract 1 at the end for the number 1.
    #          Let's use [1, x] convention to avoid off-by-one errors.
    #          Initialize:
    #             tot[v] = v
    #             r1[v] = (v+2)//3  (count of 1..v with %3==1)
    #             r2[v] = (v+1)//3  (count of 1..v with %3==2)
    #          Sieve p=2:
    #             We remove multiples of 2.
    #             Subtract count of k in [1, v//2] such that 2k has no prime factor < 2 (trivially true).
    #             So subtract tot[v//2].
    #             For residues:
    #                2k % 3 = (2 * (k%3)) % 3.
    #                k%3=1 -> 2. k%3=2 -> 1. k%3=0 -> 0.
    #                We need to subtract counts of k in [1, v//2].
    #                But our r1, r2 exclude multiples of 3? No, not yet.
    #                We need counts of k with specific residues.
    #                Let c0, c1, c2 be counts of k in [1, L] with k%3==0,1,2.
    #                c1 = (L+2)//3, c2=(L+1)//3, c0=L//3.
    #                Subtract from r1: count of k where 2k%3==1 => k%3==2. So subtract c2.
    #                Subtract from r2: count of k where 2k%3==2 => k%3==1. So subtract c1.
    #                Subtract from tot: c0+c1+c2 = L.
    #          Sieve p=3:
    #             Remove multiples of 3.
    #             k in [1, v//3].
    #             3k % 3 = 0.
    #             So we subtract all k from r1, r2? No, 3k is 0 mod 3, so it doesn't contribute to r1 or r2.
    #             So r1, r2 unchanged?
    #             But we are removing numbers divisible by 3.
    #             Numbers divisible by 3 are 0 mod 3. They are not in r1 or r2.
    #             So r1 and r2 counts remain correct (they only track 1 and 2).
    #             tot subtracts L = v//3.
    #          Sieve p>=5:
    #             Use the recurrence with r1, r2.
    #             term1 = r1[v//p] - r1[p-1]
    #             term2 = r2[v//p] - r2[p-1]
    #             If p%3==1:
    #                 r1[v] -= term1
    #                 r2[v] -= term2
    #             If p%3==2:
    #                 r1[v] -= term2
    #                 r2[v] -= term1
    #             tot[v] -= (tot[v//p] - tot[p-1])
    #
    #   After sieving up to sqrt(N), the result for a value v:
    #      pi(v) = tot[v] - 1 (exclude 1) - (number of composites remaining? No, tot[v] now counts primes + 1).
    #      Actually, after sieving up to sqrt(N), tot[v] contains 1 and all primes <= v.
    #      Because any composite <= v must have a prime factor <= sqrt(v) <= sqrt(N).
    #      So tot[v] - 1 is pi(v).
    #      Similarly, r1[v] contains 1 (if 1%3==1) and primes <= v with p%3==1.
    #         Since 1%3==1, r1[v] includes 1.
    #         So count of primes with p%3==1 is r1[v] - 1.
    #      r2[v] contains primes with p%3==2 (1 is not 2 mod 3).
    #         So count is r2[v].
    #      Check: pi(v) = (r1[v]-1) + r2[v] + (primes with p%3==0). Only p=3.
    #         If v>=3, we have prime 3.
    #         Our sieve removed multiples of 3, but did we remove 3 itself?
    #         In step p=3, we removed k in [1, v//3]. This includes k=1 -> 3.
    #         So 3 is removed from tot, r1, r2.
    #         So we need to add back the prime 3 manually if v>=3.
    #         Actually, the standard algorithm leaves primes.
    #         Wait, phi(x, a) counts numbers with NO prime factor <= p_a.
    #         So after p=3, 3 is removed.
    #         So tot[v] counts 1 and primes > 3.
    #         So pi(v) = tot[v] - 1 + (1 if v>=3 else 0) + (1 if v>=2 else 0)?
    #         Let's trace p=2. Removes 2. tot has 1, 3, 5, ...
    #         p=3. Removes 3, 9, ... tot has 1, 5, 7, ...
    #         So 2 and 3 are removed.
    #         So we need to add back primes <= sqrt(N) that were used as sieves?
    #         Actually, the final count of primes is tot[v] - 1 + (number of primes <= min(v, sqrt_limit)).
    #         Because tot[v] counts 1 and primes > sqrt_limit.
    #         So pi(v) = (tot[v] - 1) + pi(min(v, R)).
    #         Similarly for residues.
    #         We know the small primes explicitly. We can precompute their counts.
    
    # Plan:
    # 1. Generate primes up to 100000 (R).
    # 2. Implement the DP for tot, r1, r2 for values v = N//i.
    # 3. Use these to answer queries for pi(v) and pi_2(v) (primes <= v with p%3==2).
    #    pi(v) = (tot[v] - 1) + count_small_primes_le_v
    #    pi_2(v) = (r2[v]) + count_small_primes_le_v_with_p%3==2
    #       (Note: r2 does not include 1. Small primes handling: if p=2, 2%3=2. if p=3, 3%3=0.
    #        So we add count of small primes (<= R) that are 2 mod 3.
    #        But wait, if v < R, we just use the precomputed exact count.
    #        The DP is only needed for v > R.
    #        Actually, the DP gives counts for numbers with no prime factor <= R.
    #        So for v > R, the primes counted in DP are those > R.
    #        So pi(v) = (tot[v] - 1) + pi(R).
    #        pi_2(v) = r2[v] + pi_2(R).
    #        Correct.
    
    # 4. Implement the DFS for summing multiplicative functions G and H.
    #    Use the prime counting functions for the "large prime" tail.
    
    # Complexity:
    #   Prime counting DP: O(N^(3/4)) ~ 3e7 ops. In Python, might be slow.
    #   We need to optimize the inner loop.
    #   The number of states is 2*sqrt(N) = 200,000.
    #   The outer loop runs for primes up to sqrt(N) = 100,000.
    #   Total operations: sum_{p <= sqrt(N)} (number of v such that v >= p*p).
    #   This is roughly O(N^(3/4)).
    #   With PyPy it would pass. With CPython, 3e7 simple ops might take 5-10 seconds.
    #   We need to be careful.
    #   However, the number of v where v >= p*p decreases.
    #   For p > N^(1/3) ~ 2154, p*p > N^(2/3). The number of such v is small.
    #   Maybe it passes.
    
    # Let's code efficiently.
    
    R = int(N**0.5) + 2
    # Sieve small primes
    is_prime = [True] * (R + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(R**0.5)+1):
        if is_prime[i]:
            for j in range(i*i, R+1, i):
                is_prime[j] = False
    primes = [i for i, b in enumerate(is_prime) if b]
    
    # Precompute small prime counts for residues
    # pi_small[x] = count of primes <= x
    # pi2_small[x] = count of primes <= x with p%3==2
    # We can just use binary search on `primes` or precompute array if R is small (100000).
    # Array is fine.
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
        
    def get_pi(v):
        if v <= R:
            return pi_small_arr[v]
        # Use DP results
        # We need to access the DP arrays. We'll compute them globally.
        pass

    # Prepare values for DP
    # vals = sorted(list(set([N//i for i in range(1, N+1)])))
    # But N=10^10, range(1, N+1) is too big.
    # We generate vals: 1..sqrt(N) and N//1 .. N//sqrt(N)
    vals = []
    i = 1
    while i <= N:
        vals.append(i)
        nxt = N // (N // i) +
