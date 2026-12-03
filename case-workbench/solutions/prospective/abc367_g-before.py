```python
import sys

def solve():
    # Read input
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
    MAX_VAL = 1 << 20  # 2^20
    
    # Precompute binomial coefficients modulo MOD
    # We need C(n, k) where n <= N and k <= N
    # Since we need to compute sums over subsets, we'll use generating functions
    
    # The problem asks for sum over all non-empty subsequences B such that |B| % M == 0
    # of (XOR(B))^K
    
    # Let's denote f(S) = (XOR of elements in S)^K if |S| % M == 0, else 0
    # We want sum_{S subset of A, S != empty} f(S)
    
    # Approach:
    # For each possible XOR value x (0 to 2^20 - 1), count how many subsequences have XOR = x and length % M == 0
    # Then multiply by x^K and sum up.
    
    # However, directly counting is hard. Instead, we can use dynamic programming or generating functions.
    
    # Let dp[i][r][x] = number of ways to choose a subsequence from first i elements such that
    # the length mod M is r and the XOR sum is x.
    # This would be O(N * M * 2^20) which is too slow.
    
    # Alternative approach using generating functions and roots of unity filter:
    # We want to sum over all subsequences S with |S| % M == 0 of (XOR(S))^K
    # 
    # Let F(x) = sum_{S} (XOR(S))^K * z^{|S|}
    # We want the sum of coefficients where exponent of z is divisible by M.
    # Using roots of unity filter: (1/M) * sum_{j=0}^{M-1} F(w^j) where w is primitive M-th root of unity.
    # But we're working modulo 998244353, and M <= 100, so we need to be careful.
    
    # Actually, let's think differently.
    # For each bit position b (0 to 19), the contribution to the final answer depends on how many times
    # each XOR value appears.
    
    # Let's define cnt[r][x] = number of subsequences with length % M == r and XOR sum == x
    # We want sum_{x} cnt[0][x] * x^K (excluding empty set if it's counted)
    
    # We can compute this using DP:
    # dp[r][x] = number of ways to get XOR sum x with length % M == r
    # Initially: dp[0][0] = 1 (empty set)
    # For each element a in A:
    #   new_dp[r][x] = dp[r][x] + dp[(r-1)%M][x^a]
    
    # But this is O(N * M * 2^20) which is about 2e5 * 100 * 1e6 = 2e13, too slow.
    
    # We need a better approach.
    
    # Key insight: The maximum value of A_i is 2^20, so XOR sums are in [0, 2^20).
    # But N is up to 2e5, so we cannot iterate over all possible XOR sums for each element.
    
    # Alternative: Use the fact that we only care about the distribution of XOR sums modulo some structure.
    # Or use Fast Walsh-Hadamard Transform (FWHT)?
    
    # Let's reconsider the problem.
    # We want: sum_{S: |S| % M == 0, S != empty} (XOR(S))^K
    #
    # Let's expand (XOR(S))^K. Since XOR(S) is an integer, we can write it in binary.
    # But expanding (XOR(S))^K directly is complex.
    
    # Another idea: Linearity of expectation? Not directly applicable.
    
    # Let's try to swap the order of summation.
    # Instead of iterating over subsequences, iterate over possible XOR values.
    # For each x in [0, 2^20), let c[x] = number of subsequences S such that XOR(S) = x and |S| % M == 0.
    # Then answer = sum_{x} c[x] * x^K.
    #
    # How to compute c[x]?
    # Let dp[i][r] = polynomial where coefficient of x^v is the number of subsequences from first i elements
    # with length % M == r and XOR sum == v.
    # This is still too heavy.
    
    # Insight: Use generating functions with respect to length modulo M.
    # For each element a, we can either include it or not.
    # If we include it, the length increases by 1 (mod M) and XOR sum becomes x ^ a.
    #
    # Let P_r(x) be the generating function for XOR sums for subsequences with length % M == r.
    # Initially, P_0(x) = 1 (empty set), others 0.
    # For each element a:
    #   P'_r(x) = P_r(x) + P_{(r-1)%M}(x shifted by a)
    # where "shifted by a" means replacing x^v with x^(v^a).
    #
    # This shift operation is equivalent to multiplying by a certain matrix in the Walsh-Hadamard basis.
    #
    # Specifically, if we take FWHT of P_r, then shifting by a corresponds to multiplying by (-1)^{popcount(v & a)}?
    # Actually, the FWHT of a delta function at a is a specific pattern.
    #
    # Let's denote F_r = FWHT(P_r). Then the update becomes:
    # F'_r[k] = F_r[k] + F_{(r-1)%M}[k] * chi_k(a)
    # where chi_k(a) is the character value, which for XOR convolution is (-1)^{popcount(k & a)}.
    #
    # After processing all elements, we take inverse FWHT of F_0 to get P_0, then compute sum P_0[x] * x^K.
    #
    # Steps:
    # 1. Initialize F[0..M-1] as arrays of size 2^20, all zeros except F[0][0] = 1.
    # 2. For each a in A:
    #      For each r in 0..M-1:
    #          F_new[r] = F[r] + F[(r-1)%M] * chi(a)
    #      But chi(a) depends on the index k: chi_k(a) = (-1)^{popcount(k & a)}
    #      So for each k, F_new[r][k] = F[r][k] + F[(r-1)%M][k] * (-1)^{popcount(k & a)}
    #
    # 3. After processing all elements, compute P_0 = IFWHT(F[0])
    # 4. Answer = sum_{x=1}^{2^20-1} P_0[x] * x^K  (exclude x=0 if it corresponds to empty set? But empty set has XOR=0 and length=0, which is 0%M==0, so we need to subtract it if included)
    #
    # However, step 2 requires iterating over all k (2^20) for each element and each r, which is O(N * M * 2^20) again.
    #
    # But note: the multiplication by chi_k(a) is just a sign flip based on popcount(k & a).
    # And we can precompute the effect.
    #
    # Actually, we can optimize: instead of updating F[r] for each element, we can aggregate the updates.
    # Notice that for a fixed k, the update for F[r][k] only depends on the parity of popcount(k & a) for each a.
    #
    # Let's fix k. For each element a, let s_a = (-1)^{popcount(k & a)}.
    # Then the recurrence for a fixed k is:
    #   Let v_r = F[r][k] (a vector of size M)
    #   For each a: v_r <- v_r + s_a * v_{(r-1)%M}
    #
    # This is a linear transformation. For a fixed k, after processing all elements, we can compute the final v_0.
    #
    # But doing this for each k separately is still O(2^20 * N * M), which is too slow.
    #
    # Alternative: Process all k together using FWHT properties.
    #
    # Let's change perspective.
    # Define for each residue r, a function f_r: {0,1}^20 -> Z, where f_r(x) = number of subsequences with XOR sum x and length % M == r.
    # We start with f_0 = delta_0, others 0.
    # For each a, f_r <- f_r + T_a(f_{(r-1)%M}), where T_a(g)(x) = g(x^a).
    #
    # In the Walsh-Hadamard basis, T_a corresponds to pointwise multiplication by chi_a(k) = (-1)^{popcount(k & a)}.
    #
    # So if we let hat{f}_r = FWHT(f_r), then:
    #   hat{f}_r(k) <- hat{f}_r(k) + chi_a(k) * hat{f}_{(r-1)%M}(k)
    #
    # Now, for a fixed k, let u_r = hat{f}_r(k). Then for each a, we update:
    #   u_r = u_r + s_a * u_{(r-1)%M}, where s_a = (-1)^{popcount(k & a)}
    #
    # This update is independent for each k! So we can process each k separately.
    # But there are 2^20 values of k, and for each k we do O(N*M) work, total O(2^20 * N * M) ~ 1e6 * 2e5 * 100 = 2e13, too slow.
    #
    # We need to optimize further.
    #
    # Notice that s_a = (-1)^{popcount(k & a)} depends on k and a.
    # But for a fixed a, as k varies, s_a(k) is a character.
    #
    # Alternative approach: Instead of iterating over k, can we batch the updates?
    #
    # Let's consider the generating function in terms of the number of elements.
    # For each element a, we have a choice: include or not.
    # If we include, it contributes a factor of y * z^a, where y tracks length mod M, and z^a represents XOR.
    # But XOR is not additive, so standard generating functions don't apply directly.
    #
    # Back to FWHT idea.
    # The key observation: the update for each k is a linear recurrence that can be solved in closed form.
    #
    # For a fixed k, let s_i = (-1)^{popcount(k & A_i)} for i=1..N.
    # We start with u = [1, 0, 0, ..., 0] (size M), representing the empty set.
    # For each s in s_1, s_2, ..., s_N:
    #   u_new[r] = u[r] + s * u[(r-1)%M]
    #
    # This can be written as u_new = u * (I + s * Shift), where Shift is the cyclic shift matrix.
    # After N steps, u_final = u_initial * Product_{i=1}^N (I + s_i * Shift)
    #
    # Since the matrices commute (they are all polynomials in Shift), we can combine them.
    # Let P(y) = Product_{i=1}^N (1 + s_i * y) in the ring Z[y]/(y^M - 1).
    # Then u_final[0] is the constant term of P(y) (since we start with u[0]=1).
    # Actually, u_final = [coeff of y^0, y^1, ..., y^{M-1}] in P(y), but we started with 1 (which is y^0).
    # More precisely, if we represent the state as a polynomial U(y) = sum_{r=0}^{M-1} u_r y^r,
    # then initially U(y) = 1.
    # For each s_i, U(y) <- U(y) * (1 + s_i * y) mod (y^M - 1).
    # After all elements, we want the coefficient of y^0 in U(y).
    #
    # So for fixed k, let S = sum_{i: s_i=1} 1, D = sum_{i: s_i=-1} 1. Note S+D=N.
    # Then P(y) = (1+y)^S * (1-y)^D mod (y^M - 1).
    # We need the constant term of this polynomial.
    #
    # How to compute the constant term of (1+y)^S * (1-y)^D mod (y^M - 1)?
    # We can expand (1+y)^S = sum_{i=0}^S C(S,i) y^i
    # (1-y)^D = sum_{j=0}^D C(D,j) (-1)^j y^j
    # Then the product is sum_{i,j} C(S,i)*C(D,j)*(-1)^j y^{i+j}
    # The constant term mod (y^M - 1) is the sum over all i,j such that i+j ≡ 0 (mod M) of C(S,i)*C(D,j)*(-1)^j.
    #
    # So for fixed k, let S_k = number of i such that popcount(k & A_i) is even, D_k = number such that odd.
    # Then c_k = sum_{t=0}^{M-1} [sum_{i≡t (mod M)} C(S_k, i)] * [sum_{j≡-t (mod M)} C(D_k, j)*(-1)^j]
    # Actually, we need sum_{i+j ≡0 mod M} C(S_k,i) * C(D_k,j) * (-1)^j.
    #
    # This can be computed using roots of unity filter again, but now for each k, and M is small (<=100).
    # Specifically, let A_t = sum_{i≡t mod M} C(S_k, i)
    #           B_t = sum_{j≡t mod M} C(D_k, j)*(-1)^j
    # Then c_k = sum_{t=0}^{M-1} A_t * B_{(-t) mod M}
    #
    # To compute A_t and B_t quickly, we can use the fact that:
    # A_t = (1/M) * sum_{r=0}^{M-1} w^{-rt} * (1 + w^r)^{S_k}
    # where w is a primitive M-th root of unity.
    # Similarly for B_t.
    #
    # But we are working modulo 998244353, which is prime. Does it contain a primitive M-th root of unity?
    # 998244353 = 119*2^23 + 1, so it has roots of unity for orders dividing 2^23.
    # Since M<=100, and 100 divides 2^23? No, 100=4*25, and 25 does not divide 2^23.
    # So we may not have a primitive M-th root of unity in the field.
    #
    # Alternative: Since M is small (<=100), we can compute the polynomial (1+y)^S * (1-y)^D mod (y^M-1) by direct convolution in O(M^2) or O(M log M) if we had FFT, but M is small so O(M^2) is acceptable.
    # But S and D can be up to 2e5, so we cannot expand the polynomials fully.
    #
    # However, we only need the result mod (y^M - 1), so we can compute the polynomial modulo y^M - 1 by keeping only exponents mod M.
    # We can use dynamic programming or exponentiation by squaring in the ring Z[y]/(y^M-1).
    #
    # Specifically, we want to compute (1+y)^S * (1-y)^D mod (y^M - 1).
    # We can compute (1+y)^S mod (y^M-1) using exponentiation by squaring in O(M^2 log S) or O(M log M log S) with FFT, but M<=100, so O(M^2 log S) is about 10000 * 18 = 180000 per k, and 2^20 * 180000 is way too big.
    #
    # We need a different approach.
    #
    # Let's go back.
    # For each k, we need c_k = [y^0] (1+y)^{S_k} (1-y)^{D_k} mod (y^M - 1)
    # = (1/M) * sum_{r=0}^{M-1} (1 + w^r)^{S_k} (1 - w^r)^{D_k}   [by roots of unity filter]
    # where w is a primitive M-th root of unity in some extension field.
    #
    # But since we are summing over k later, and then taking inverse FWHT, perhaps we can swap sums.
    #
    # Recall that the final answer is:
    #   ans = sum_{x} (IFWHT(F[0])[x]) * x^K - (0^K if empty set is included)
    # But IFWHT(F[0])[x] = (1/2^20) * sum_{k} F[0][k] * (-1)^{popcount(x & k)}
    # And F[0][k] = c_k as defined above.
    #
    # So ans = (1/2^20) * sum_{x} x^K * sum_{k} c_k * (-1)^{popcount(x & k)} 
    #        = (1/2^20) * sum_{k} c_k * sum_{x} x^K * (-1)^{popcount(x & k)}
    #
    # Let G(k) = sum_{x=0}^{2^20-1} x^K * (-1)^{popcount(x & k)}
    # Then ans = (1/2^20) * sum_{k} c_k * G(k)
    #
    # Now, c_k = (1/M) * sum_{r=0}^{M-1} (1 + w^r)^{S_k} (1 - w^r)^{D_k}
    # But S_k + D_k = N, and S_k - D_k = sum_{i} (-1)^{popcount(k & A_i)} 
    # Let T_k = sum_{i} (-1)^{popcount(k & A_i)} = S_k - D_k
    # Then S_k = (N + T_k)/2, D_k = (N - T_k)/2
    #
    # So c_k = (1/M) * sum_{r=0}^{M-1} (1 + w^r)^{(N+T_k)/2} (1 - w^r)^{(N-T_k)/2}
    #        = (1/M) * sum_{r=0}^{M-1} [(1+w^r)(1-w^r)]^{N/2} * [(1+w^r)/(1-w^r)]^{T_k/2} ? Not quite, because exponents may not be integers.
    #
    # Actually, (1+w^r)^{S_k} (1-w^r)^{D_k} = (1-w^{2r})^{N/2} * ... only if N is even, etc. This is messy.
    #
    # Given the complexity, and constraints (N,K<=2e5, M<=100, A_i<2^20), there must be a simpler combinatorial insight.
    #
    # Let me try small cases.
    # Suppose M=1. Then every non-empty subsequence counts.
    # Answer = sum_{S non-empty} (XOR(S))^K
    # This is still hard.
    #
    # Another idea: Since K can be large, but the XOR sum is at most 2^20, we can precompute x^K mod MOD for x in [0, 2^20).
    #
    # Let's consider the contribution of each bit.
    # But (XOR(S))^K is not linear, so bit contributions are not independent.
    #
    # Perhaps use the fact that the function x^K can be represented in the Walsh-Hadamard basis.
    # Let H be the Hadamard matrix. Then x^K = sum_{k} hat{f}(k) * chi_k(x)
    # where hat{f}(k) = (1/2^20) * sum_{x} x^K * chi_k(x) = (1/2^20) * G(k) as defined earlier.
    #
    # Then sum_{S} (XOR(S))^K * [|S|%M==0] = sum_{S} [sum_{k} hat{f}(k) * chi_k(XOR(S))] * [|S|%M==0]
    # = sum_{k} hat{f}(k) * sum_{S} chi_k(XOR(S)) * [|S|%M==0]
    # = sum_{k} hat{f}(k) * c_k' 
    # where c_k' = sum_{S: |S|%M==0} chi_k(XOR(S))
    #
    # But chi_k(XOR(S)) = product_{i in S} chi_k(A_i) = product_{i in S} (-1)^{popcount(k & A_i)}
    # Let s_i = (-1)^{popcount(k & A_i)}
    # Then c_k' = sum_{S: |S|%M==0} product_{i in S} s_i
    #
    # This is exactly what we had before! And we know that for fixed k, this is the constant term of Product_{i} (1 + s_i y) mod (y^M - 1)
    # = [y^0] (1+y)^{S_k} (1-y)^{D_k} mod (y^M - 1)
    #
    # So we are back to the same expression.
    #
    # Now, to compute this efficiently for all k, notice that T_k = sum_{i} s_i = sum_{i} (-1)^{popcount(k & A_i)} 
    # is exactly the FWHT of the frequency array of A evaluated at k.
    #
    # Let freq[x] = number of times x appears in A.
    # Then T_k = sum_{x} freq[x] * (-1)^{popcount(k & x)} = FWHT(freq)[k]
    #
    # So we can compute T_k for all k in O(20 * 2^20) using FWHT.
    #
    # Then for each k, we have T_k, and we can compute S_k = (N + T_k)//2, D_k = (N - T_k)//2.
    # Note: T_k has the same parity as N, because T_k = sum s_i, and s_i = ±1, so T_k ≡ N mod 2.
    # So S_k and D_k are integers.
    #
    # Then c_k = [y^0] (1+y)^{S_k} (1-y)^{D_k} mod (y^M - 1)
    #
    # Now, how to compute this for each k quickly?
    # Since M is small (<=100), we can precompute a table for all possible (S, D) pairs? But S and D can be up to 2e5, so too many.
    #
    # Instead, for each k, we compute the polynomial P(y) = (1+y)^{S_k} (1-y)^{D_k} mod (y^M - 1) in O(M^2) or O(M log M) time.
    # With M<=100, O(M^2) = 10000 per k, and 2^20 ≈ 1e6, so total 1e10, which is too slow in Python.
    #
    # We need O(M) or O(1) per k.
    #
    # Notice that (1+y)^{S} (1-y)^{D} = (1-y^2)^{min(S,D)} * (1+y)^{S-min} * (1-y)^{D-min} , but not helpful.
    #
    # Another idea: Use generating function properties.
    # Let Q(y) = (1+y)^S (1-y)^D.
    # We want the sum of coefficients of y^{jM} in Q(y).
    # = (1/M) * sum_{r=0}^{M-1} Q(w^r) where w = e^{2πi/M}
    #
    # So c_k = (1/M) * sum_{r=0}^{M-1} (1 + w^r)^{S_k} (1 - w^r)^{D_k}
    #
    # Now, if we work in complex numbers, but we need exact integer arithmetic modulo 998244353.
    # Since M<=100, we can find a prime modulus that has a primitive M-th root of unity, but our modulus is fixed to 998244353.
    #
    # Check if 998244353 has a primitive M-th root of unity for M<=100.
    # The multiplicative order of the field is 998244352 = 2^23 * 7 * 17.
    # So it has primitive d-th roots of unity iff d divides 998244352.
    # For M=100=2^2*5^2, 5^2=25 does not divide 998244352, so no primitive 100th root.
    # Similarly for any M divisible by 25, 49, etc.
    #
    # So we cannot use roots of unity in the field.
    #
    # Alternative: Since M is small, we can compute the polynomial (1+y)^S (1-y)^D mod (y^M-1) using exponentiation in the ring.
    # Represent a polynomial mod (y^M-1) as a list of M coefficients.
    # Multiplication of two such polynomials takes O(M^2).
    # Exponentiation by squaring takes O(M^2 log exponent).
    # For each k, we do two exponentiations: (1+y)^S and (1-y)^D, then multiply, total O(M^2 (log S + log D)) = O(M^2 log N).
    # With M=100, log N≈18, so 10000*18=180000 per k, and 2^20≈1e6, total 1.8e11 operations, too slow.
    #
    # We must optimize across k.
    #
    # Notice that S_k and D_k depend on T_k, and T_k = FWHT(freq)[k].
    # The values of T_k range from -N to N in steps of 2.
    # There are at most N+1 distinct values of T_k.
    # So we can group k by T_k.
    #
    # Let count[t] = number of k such that T_k = t.
    # But we also need to compute sum_{k: T_k=t} G(k) for the final answer.
    #
    # Recall: ans = (1/2^20) * sum_{k} c_k * G(k)
    # and c_k depends only on T_k (since S_k=(N+T_k)/2, D_k=(N-T_k)/2).
    # Let h(t) = c_k for any k with T_k = t.
    # Then ans = (1/2^20) * sum_{t} h(t) * sum_{k: T_k=t} G(k)
    #
    # Now, G(k) = sum_{x} x^K * (-1)^{popcount(x & k)}
    # This is the FWHT of the function f(x)=x^K evaluated at k.
    # Let F = FWHT(f), then F[k] = G(k).
    # So sum_{k: T_k=t} G(k) = sum_{k: FWHT(freq)[k]=t} F[k]
    #
    # How to compute this sum for each t?
    # We can iterate over k, compute T_k and F[k], and accumulate.
    # Steps:
    # 1. Compute freq array of A, size 2^20.
    # 2. Compute T = FWHT(freq)  --> array of size 2^20, T[k] = sum_x freq[x]*(-1)^{popcount(k&x)}
    # 3. Compute f(x) = x^K mod MOD for x in [0, 2^20)
    # 4. Compute F = FWHT(f)  --> F[k] = G(k)
    # 5. Group by t: for each t, sum_G[t] = sum_{k: T[k]==t} F[k]
    # 6. For each t that appears, compute h(t) = [y^0] (1+y)^{(N+t)/2} (1-y)^{(N-t)/2} mod (y^M-1)
    # 7. ans = (1/2^20) * sum_{t} h(t) * sum_G[t]  mod MOD
    # 8. Subtract the empty set if necessary: the empty set has XOR=0, length=0 (which is 0%M==0), and score=0^K. 
    #    If K>0, 0^K=0, so no subtraction needed. If K=0, 0^0=1, but the problem says non-empty subsequences, so we must subtract 1 if K=0.
    #    But the problem states: non-empty subsequences, and our method includes the empty set in the DP (we started with u=[1,0,...]).
    #    So we need to subtract the contribution of the empty set.
    #    Empty set: XOR=0, length=0, so if 0%M==0 (which is true), then score = 0^K.
    #    If K>0, 0^K=0, so subtract 0.
    #    If K=0, 0^0=1, so subtract 1.
    #    But the problem says non-empty, so we always subtract the empty set's contribution.
    #    However, in our formulation, c_k includes the empty set? Let's see: 
    #       We started with u=[1,0,...] for the empty set.
    #       Then we multiplied by (1+s_i y) for each element, which corresponds to including or not.
    #       So yes, the empty set is included.
    #    Therefore, after computing the total sum including empty set, subtract (0^K) if the empty set was counted (which it was).
    #    Since the empty set has XOR=0, its contribution is 0^K.
    #    So if K==0, subtract 1; else subtract 0.
    #
    # Now, the bottleneck is step 6: computing h(t) for each distinct t.
    # How many distinct t? T[k] ranges from -N to N, step 2, so at most N+1 values.
    # N<=2e5, so we might have up to 2e5 distinct t.
    # For each t, we compute h(t) in O(M^2) or O(M log M) time.
    # With M=100, O(M^2)=10000, total 2e5 * 10000 = 2e9, which might be borderline in C++ but in Python it's too slow.
    #
    # We need to compute h(t) faster.
    #
    # h(t) = [y^0] (1+y)^S (1-y)^D mod (y^M-1) with S=(N+t)/2, D=(N-t)/2.
    # = (1/M) * sum_{r=0}^{M-1} (1 + w^r)^S (1 - w^r)^D   [in complex numbers]
    #
    # But since we can't use complex numbers, and M is small, perhaps precompute for all possible S,D? 
    # But S and D can be large.
    #
    # Notice that (1+y)^S (1-y)^D = (1-y^2)^D * (1+y)^{S-D} if S>=D, etc.
    # Let diff = S - D = t.
    # Then (1+y)^S (1-y)^D = (1-y^2)^D * (1+y)^t   if t>=0
    #                      = (1-y^2)^S * (1-y)^{-t}   if t<0
    #
    # But negative exponents are problematic.
    #
    # Alternatively, we can use dynamic programming to compute the polynomial for a given (S,D) in O(M) time if we precompute binomial coefficients.
    # Specifically, the coefficient of y^j in (1+y)^S (1-y)^D is sum_{i} C(S, i) * C(D, j-i) * (-1)^{j-i}
    # Then h(t) = sum_{j ≡0 mod M} coeff_j
    # = sum_{i} C(S, i) * (-1)^{j-i} * C(D, j-i) for j=i+(j-i) ≡0 mod M.
    # Let k = j-i, then j = i+k, so i+k ≡0 mod M => k ≡ -i mod M.
    # So h(t) = sum_{i=0}^S C(S, i) * [sum_{k≡-i mod M} C(D, k) * (-1)^k]
    #
    # Let B[D][r] = sum_{k≡r mod M} C(D, k) * (-1)^k
    # Then h(t) = sum_{i=0}^S C(S, i) * B[D][(-i) mod M]
    #
    # Now, if we precompute B[d][r] for d in [0, N] and r in [0, M-1], that's O(N*M) = 2e5*100=2e7, acceptable.
    # Similarly, we need to compute for each t, S=(N+t)/2, D=(N-t)/2, then
    # h(t) = sum_{i=0}^S C(S, i) * B[D][(-i) mod M]
    #
    # But this sum is over i, and S can be up to 2e5, so O(S) per t, and there are O(N) distinct t, total O(N^2)=4e10, too slow.
    #
    # However, note that B[D][r] is periodic in i with period M? Not exactly.
    #
    # Let's define for fixed D, the array C_D[i] = C(S, i) is not fixed because S changes with t.
    #
    # Another way: 
    # h(t) = sum_{i} C(S, i) * B[D][(-i) mod M]
    # = sum_{r=0}^{M-1} B[D][r] * sum_{i≡-r mod M} C(S, i)
    #
    # Let A[S][r] = sum_{i≡r mod M} C(S, i)
    # Then h(t) = sum_{r=0}^{M-1} B[D][r] * A[S][(-r) mod M]
    #
    # Now, if we precompute A[s][r] for s in [0, N] and r in [0, M-1], that's O(N*M)=2e7.
    # Similarly for B[d][r] = sum_{k≡r mod M} C(d, k)*(-1)^k, also O(N*M).
    #
    # Then for each distinct t, we get S=(N+t)/2, D=(N-t)/2, and compute h(t) in O(M) time.
    # Number of distinct t is at most N+1, so total O(N*M) = 2e5*100=2e7, acceptable in Python.
    #
    # Steps summary:
    # Precomputation:
    #   - Precompute binomial coefficients C(n, k) mod MOD for n up to N, k up to N? But we only need row sums modulo M.
    #     Actually, we need A[s][r] = sum_{i≡r mod M} C(s, i) for s in [0, N], r in [0, M-1].
    #     Similarly, B[d][r] = sum_{k≡r mod M} C(d, k)*(-1)^k.
    #
    #   How to compute A[s][r] for all s,r?
    #     We can use dynamic programming or generating functions.
    #     Note: sum_{i} C(s, i) x^i = (1+x)^s.
    #     Then A[s][r] = (1/M) * sum_{j=0}^{M-1} w^{-jr} (1+w^j)^s, but again root of unity issue.
    #
    #   Since M is small, we can compute A[s][r] iteratively.
    #     A[0][0] = 1, others 0.
    #     A[s][r] = A[s-1][r] + A[s-1][(r-1) mod M]   because C(s,i)=C(s-1,i)+C(s-1,i-1)
    #     Similarly for B[d][r]: 
    #        B[d][r] = sum_{k≡r} C(d,k)(-1)^k
    #        C(d,k)=C(d-1,k)+C(d-1,k-1)
    #        So B[d][r] = B[d-1][r] + (-1) * B[d-1][(r-1) mod M]   ??? Let's check:
    #           sum_{k≡r} [C(d-1,k) + C(d-1,k-1)] (-1)^k
    #           = sum_{k≡r} C(d-1,k)(-1)^k + sum_{k≡r} C(d-1,k-1)(-1)^k
    #           = B[d-1][r] + sum_{j≡r-1} C(d-1,j) (-1)^{j+1}   [let j=k-1]
    #           = B[d-1][r] - B[d-1][(r-1) mod M]
    #
    #     So recurrence:
    #        A[s][r] = (A[s-1][r] + A[s-1][(r-1) % M]) % MOD
    #        B[d][r] = (B[d-1][r] - B[d-1][(r-1) % M]) % MOD
    #
    #     Base: A[0][0]=1, B[0][0]=1 (since C(0,0)=1, (-1)^0=1), others 0.
    #
    #   This DP is O(N*M) = 2e5*100=2e7, acceptable.
    #
    # Main algorithm:
    #   Step 1: Read input.
    #   Step 2: Create freq array of size 2^20, populate with counts of A_i.
    #   Step 3: Compute T = FWHT(freq)  --> T[k] for k in [0, 2^20)
    #   Step 4: Precompute f(x) = pow(x, K, MOD) for x in [0, 2^20). Note: 0^K = 0 if K>0, 1 if K=0.
    #   Step 5: Compute F = FWHT(f)  --> F[k] = G(k)
    #   Step 6: Precompute A[s][r] and B[d][r] for s,d in [0, N], r in [0, M-1] using DP.
    #   Step 7: Create a dictionary or array to accumulate sum_G[t] = sum_{k: T[k]==t} F[k]
    #            Since T[k] can be negative, map t to an index.
    #   Step 8: For each distinct t that appears:
    #            S = (N + t) // 2
    #            D = (N - t) // 2
    #            If S < 0 or D < 0 or S > N or D > N, skip (shouldn't happen).
    #            Compute h(t) = sum_{r=0}^{M-1} B[D][r] * A[S][(-r) % M]  mod MOD
    #            Add h(t) * sum_G[t] to total.
    #   Step 9: total = total * inv(2^20) mod MOD
    #   Step 10: If K == 0, subtract 1 (for the empty set), else subtract 0.
    #            But note: the empty set has XOR=0, and 0^0=1, and it was included.
    #            The problem asks for non-empty subsequences, so subtract the empty set's contribution.
    #   Step 11: Print total mod MOD.
    #
    # Implementation details:
    #   - FWHT for XOR convolution: 
    #        for i in range(L):
