import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    a = list(map(int, data[1:n+1]))
    
    # Separate elements into even-indexed (0-based) and odd-indexed (0-based) lists
    # 0-based even indices correspond to 1-based odd positions (must start here)
    evens = []
    odds = []
    
    for i in range(n):
        if i % 2 == 0:
            evens.append(a[i])
        else:
            odds.append(a[i])
            
    # We need to select a subsequence alternating between evens and odds, starting with evens.
    # Let dp0 be the max sum of a valid sequence ending with an even-indexed element.
    # Let dp1 be the max sum of a valid sequence ending with an odd-indexed element.
    # Initially, no elements selected.
    
    # However, we can pick any subsequence. Since the order in 'evens' and 'odds' preserves the original relative order,
    # and any element in 'evens' at index i comes before any element in 'odds' at index j if 2*i < 2*j+1 (always true for same i,j? No).
    # Actually, the constraint is just that we pick e1 from evens, then o1 from odds such that original_index(e1) < original_index(o1).
    # Since evens are at 0, 2, 4... and odds at 1, 3, 5..., if we pick the k-th element of evens (index 2k) and the m-th element of odds (index 2m+1),
    # we need 2k < 2m+1. This is true if k <= m.
    # Similarly, transitioning from odds (index 2m+1) to next evens (index 2p) requires 2m+1 < 2p => p >= m+1.
    # This structure suggests we can process sequentially or use DP.
    # But notice: we can simply take all positive numbers? No, because of the alternation constraint.
    # If we have a positive number in evens, we can take it. Then if we have a positive in odds after it, we can take it, etc.
    # But what if we have negative numbers? We might skip them.
    # Actually, the optimal strategy is:
    #   We can restart the chain at any even index.
    #   So dp0[i] = max(0, max_{j < i} (dp1[j])) + evens[i] ? No, we can also just start fresh at evens[i] if evens[i] > 0?
    #   Actually, we can choose to start a new sequence at any even element. So the base value for an even element is max(0, best_ending_odd_before) + val.
    #   But if val is negative, maybe we don't want to extend? But we might be forced to if we want to reach a later large positive?
    #   No, we can always skip. The sequence doesn't have to be contiguous in the evens/odds arrays.
    #   So:
    #     best_even = maximum sum of a valid alternating sequence ending with an even-indexed element processed so far.
    #     best_odd = maximum sum of a valid alternating sequence ending with an odd-indexed element processed so far.
    #
    #   However, the "processed so far" must respect the index ordering.
    #   Since we iterate through the original array, we can update on the fly.
    #   But it's easier to note:
    #     Any valid sequence is of the form: e_i1, o_j1, e_i2, o_j2, ...
    #     with i1 <= j1 < i2 <= j2 < ... (indices in the evens/odds arrays, roughly).
    #   Actually, simpler:
    #     Let f0 = max sum ending in an even position (available to be extended by an odd)
    #     Let f1 = max sum ending in an odd position (available to be extended by an even)
    #     Initialize f0 = -inf, f1 = -inf. But we can start a sequence at any even.
    #     Actually, we can consider f0 as the best sum ending with an even, and we can always start a new sequence with just that even if it's beneficial?
    #     But if the even is negative, starting a new sequence with it is worse than empty. However, the problem allows the final stack to be non-empty?
    #     Wait, the problem says "maximum possible value of the sum". If all numbers are negative, we might still have to pick one?
    #     Sample 2: N=1, A=[-1]. Output -1. So we must pick at least one if N>=1? 
    #     Actually, operations: i=1, must append (cannot pop empty). So stack = [-1], sum = -1.
    #     So we cannot have an empty stack if N>=1? 
    #     Wait, if N=2, A=[-5, -5]. 
    #       Op1: push -5 -> [-5]
    #       Op2: pop -> [] (sum 0) OR push -5 -> [-5, -5] (sum -10).
    #       Max sum is 0? 
    #     But the problem says "Print the maximum possible value of the sum of the elements of S after all operations."
    #     If S is empty, sum is 0.
    #     Is it possible to have empty stack? Yes, if we do push, pop, push, pop...
    #     So if we can achieve 0, and all numbers are negative, 0 is better than negative.
    #     But Sample 2 output is -1. Why?
    #       N=1. Operations: only one. Must be push (since pop requires non-empty). So stack = [A1]. Sum = A1 = -1.
    #       Cannot be empty.
    #     So the final stack size must have the same parity as N? 
    #       Start 0. Each op changes size by +1 or -1. After N ops, size ≡ N (mod 2).
    #       So if N is odd, final size is odd (>=1). If N is even, final size is even (>=0).
    #     Therefore, if N is even, we can have empty stack (sum 0). If N is odd, we must have at least 1 element.
    #
    #   Back to DP:
    #     We traverse the array from left to right.
    #     We maintain:
    #       best_ending_even: max sum of a valid alternating sequence ending at an even index (0-based) seen so far.
    #       best_ending_odd: max sum of a valid alternating sequence ending at an odd index (0-based) seen so far.
    #
    #     When we encounter an even index i with value x:
    #       We can start a new sequence: [x]. Sum = x.
    #       Or extend a sequence ending at an odd index j < i: best_ending_odd + x.
    #       So new_best_ending_even = max(x, best_ending_odd + x) if best_ending_odd is not -inf, else x.
    #       But wait, can we extend multiple times? No, we just take the best previous odd.
    #       Also, we can choose not to include this x in any sequence? Yes, but then best_ending_even remains the old one?
    #       No, best_ending_even should be the max over all sequences ending at or before current position? 
    #       Actually, we want to update the state for the current position to allow future extensions.
    #       Let's define:
    #         dp0 = max sum of a valid sequence ending with an even index (strictly the last element is this even index)
    #         dp1 = max sum of a valid sequence ending with an odd index
    #       But we want to carry forward the best so far? 
    #       Alternatively, let:
    #         max0 = maximum sum of a valid sequence ending with an even index encountered so far.
    #         max1 = maximum sum of a valid sequence ending with an odd index encountered so far.
    #       When processing an even element x:
    #         We can form a sequence ending here by:
    #           - Starting new: x
    #           - Extending a sequence ending with an odd: max1 + x (if max1 exists)
    #         So current_val = x
    #         if max1 != -inf: current_val = max(current_val, max1 + x)
    #         Then update max0 = max(max0, current_val)? 
    #         But wait, if we update max0 globally, then a later odd might extend an earlier even that was better than the current one?
    #         Yes, that's correct. The odd element can extend ANY previous even.
    #         So we maintain global max0 and max1.
    #
    #     Algorithm:
    #       max0 = -10**30  # best sum ending with even
    #       max1 = -10**30  # best sum ending with odd
    #       
    #       For i in 0..N-1:
    #         x = A[i]
    #         if i % 2 == 0: # even index
    #             # Can start new or extend odd
    #             val = x
    #             if max1 != -10**30:
    #                 val = max(val, max1 + x)
    #             # Update max0
    #             if val > max0:
    #                 max0 = val
    #         else: # odd index
    #             # Can only extend even (cannot start with odd)
    #             if max0 != -10**30:
    #                 val = max0 + x
    #                 if val > max1:
    #                     max1 = val
    #
    #     After processing, the answer depends on N.
    #     If N is even: we can have empty stack (sum 0). Also we can have sequences ending in even or odd?
    #       Final stack size must be even. 
    #       Sequence length k: 
    #         If ends with even (0-based), then indices: even, odd, even, ..., even. Length is odd? 
    #         Let's count: 
    #           [e] -> len 1 (odd) -> stack size 1 (odd) -> N must be odd.
    #           [e, o] -> len 2 (even) -> stack size 2 (even) -> N must be even.
    #           [e, o, e] -> len 3 (odd) -> stack size 3 (odd) -> N must be odd.
    #         So if N is even, we need a sequence of even length -> ends with odd.
    #         Or empty sequence (length 0).
    #       So answer = max(0, max1) if N even.
    #     If N is odd: we need sequence of odd length -> ends with even.
    #       Answer = max0 (since we must have at least one element, and max0 is the best ending with even).
    #       But what if max0 is very negative? We have no choice, must take it.
    #
    #     Let's test Sample 1: N=6 (even), A = [3, -1, -4, 5, -9, 2]
    #       i=0 (even), x=3: val = 3. max0=3.
    #       i=1 (odd), x=-1: val = max0 + (-1) = 2. max1=2.
    #       i=2 (even), x=-4: val = max(-4, max1 + (-4)= -2) = -2. max0 = max(3, -2) = 3.
    #       i=3 (odd), x=5: val = max0 + 5 = 8. max1 = max(2, 8) = 8.
    #       i=4 (even), x=-9: val = max(-9, 8-9=-1) = -1. max0 = max(3, -1)=3.
    #       i=5 (odd), x=2: val = 3+2=5. max1 = max(8, 5)=8.
    #       N even -> ans = max(0, max1) = max(0, 8) = 8. Correct.
    #
    #     Sample 2: N=1 (odd), A=[-1]
    #       i=0 (even), x=-1: val=-1. max0=-1.
    #       N odd -> ans = max0 = -1. Correct.
    #
    #     Sample 3: N=20 (even). 
    #       We expect 369.
    #
    #     Edge: all negatives, N even.
    #       A = [-5, -5]. 
    #       i0: x=-5, max0=-5.
    #       i1: x=-5, val=-10, max1=-10.
    #       ans = max(0, -10) = 0. Correct (push, pop).
    #
    #     Edge: all negatives, N odd.
    #       A = [-5]. 
    #       i0: max0=-5. ans=-5. Correct.
    #
    #     One more: A = [10, -100, 10], N=3 (odd).
    #       i0 (10): max0=10.
    #       i1 (-100): max1 = 10-100 = -90.
    #       i2 (10): val = max(10, -90+10=-80) = 10. max0 = max(10, 10)=10.
    #       ans = 10. 
    #       Operations: push 10, pop (removes 10? no, stack was [10], pop -> []), push 10 -> [10]. Sum=10.
    #       Or: push 10, push -100, push 10 -> [10, -100, 10] sum=-80.
    #       Or: push 10, push -100, pop -> [10]. Sum=10.
    #       Correct.
    #
    #     What if A = [10, 20, 30], N=3.
    #       i0: 10 -> max0=10.
    #       i1: 20 -> max1=30.
    #       i2: 30 -> val = max(30, 30+30=60) -> 60. max0=60.
    #       ans=60. 
    #       Ops: push 10, push 20, push 30 -> [10,20,30] sum=60. 
    #       But wait, can we get 10+30=40? 
    #         push 10, push 20, pop (removes 20) -> [10], then push 30 -> [10,30]. Sum=40.
    #       But 60>40, so 60 is better.
    #       Our DP took 10+20+30. Is that valid? 
    #         Indices: 0(e), 1(o), 2(e). Alternating? e, o, e. Yes.
    #         Stack: [10, 20, 30]. Valid.
    #
    #     What if A = [10, -1, 30], N=3.
    #       i0: 10 -> max0=10.
    #       i1: -1 -> max1=9.
    #       i2: 30 -> val = max(30, 9+30=39) -> 39. max0=39.
    #       ans=39. 
    #       Sequence: 10, -1, 30. Sum=39.
    #       Alternative: skip -1? 
    #         To skip -1: push 10, pop (stack empty), push 30 -> [10,30]? 
    #         But operations: 
    #           i0: push 10 -> [10]
    #           i1: pop -> [] (uses op1 to pop, so A[1] is ignored)
    #           i2: push 30 -> [30]. Sum=30.
    #         Or: 
    #           i0: push 10
    #           i1: push -1 -> [10, -1]
    #           i2: pop -> [10]. Sum=10.
    #         How to get [10, 30]? 
    #           Need: push 10, (something to remove nothing? no), push 30. 
    #           But between 10 and 30, we have index1. We must do an op. 
    #           If we push -1, then we have [10,-1]. Then to get [10,30], we need to pop -1 and push 30? 
    #           But we only have one op at i2. 
    #           So at i2, we can either push 30 (-> [10,-1,30]) or pop (-> [10]).
    #           We cannot get [10,30] directly because the -1 is in the way unless we pop it, but popping it uses the op at i2, so we can't push 30.
    #         Therefore, to have 10 and 30 in the stack, we must have pushed -1 and not popped it? Or popped it earlier?
    #         If we pop at i1: then stack becomes []. Then at i2 push 30 -> [30]. We lost 10.
    #         So indeed, we cannot have 10 and 30 without -1 in between if we push -1. 
    #         But our DP considered the sequence [10, -1, 30] which is valid and sum=39.
    #         Is there a way to get 40? No.
    #         So 39 is correct.
    #
    #     Therefore, the logic holds.
    
    NEG_INF = -10**30
    max0 = NEG_INF  # best sum ending with even index (0-based)
    max1 = NEG_INF  # best sum ending with odd index (0-based)
    
    for i in range(n):
        x = a[i]
        if i % 2 == 0:
            # Even index
            current = x
            if max1 != NEG_INF:
                if max1 + x > current:
                    current = max1 + x
            if current > max0:
                max0 = current
        else:
            # Odd index
            if max0 != NEG_INF:
                current = max0 + x
                if current > max1:
                    max1 = current
    
    if n % 2 == 0:
        # N even: final stack size even -> sequence length even (ends with odd) or empty (0)
        ans = max(0, max1) if max1 != NEG_INF else 0
    else:
        # N odd: final stack size odd -> sequence length odd (ends with even)
        ans = max0  # must be at least one element, and max0 is the best we can do
        
    print(ans)

solve()
