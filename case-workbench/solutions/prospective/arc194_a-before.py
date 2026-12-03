```python
import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    n = int(data[0])
    a = list(map(int, data[1:n+1]))
    
    # dp[i] represents the maximum sum of the stack after processing the first i elements
    # However, we need to track the state more carefully.
    # Let's think about the structure of operations.
    # At each step i, we either push A_i or pop.
    # If we push, the stack size increases by 1.
    # If we pop, the stack size decreases by 1.
    # The stack size must never be negative.
    # We want to maximize the sum of elements remaining in the stack.
    
    # Notice that if we decide to keep a set of indices in the final stack, say indices i1, i2, ..., ik
    # where i1 < i2 < ... < ik, then for each element kept, it must have been pushed.
    # For each element not kept, it was either never pushed (impossible, we must do one op per element)
    # or pushed and then popped later.
    # Actually, the operation is: for each i, either push A_i or pop.
    # This means the sequence of operations is a sequence of 'P' (push) and 'O' (pop).
    # Let x_i = 1 if we push A_i, x_i = -1 if we pop.
    # The condition is that the prefix sums of x must be non-negative, and the final stack size is sum(x_i).
    # But wait, if we pop, we remove the *last* element. Which element is removed?
    # It depends on the history.
    
    # Let's reframe:
    # We process A_1, A_2, ..., A_N.
    # At step i, we choose to either add A_i to the stack or remove the top.
    # We want to maximize the final sum.
    
    # Key observation:
    # Consider the final stack. It consists of some subsequence of A, say A_{i1}, A_{i2}, ..., A_{ik} with i1 < i2 < ... < ik.
    # For this to be valid, between i_j and i_{j+1}, the number of pushes must equal the number of pops plus 1 (to account for the next push)?
    # Actually, let's think about the net effect.
    # Let's define the state by the current stack content? Too expensive.
    # Instead, note that the decision at step i affects the future availability of elements to be popped.
    
    # Alternate approach: Greedy with a twist?
    # Or Dynamic Programming?
    # Let dp[i][j] = max sum using first i elements with stack size j.
    # j can go up to N, so O(N^2) is too slow (N=2e5).
    
    # Let's look at the structure again.
    # When we push A_i, it goes on top. When we pop, the top is removed.
    # So the elements that remain in the stack are those that were pushed and never popped.
    # Moreover, if an element A_i is in the final stack, then all elements pushed after it and before it is covered by pops must be gone?
    # Actually, the stack is LIFO. So if A_i is in the final stack, and A_j (j>i) is also in the final stack, then any element pushed between i and j must have been popped before A_j was pushed? No.
    # Example: Push A1, Push A2, Pop (removes A2), Push A3. Stack: [A1, A3]. 
    # Here A1 and A3 remain. A2 was pushed and popped.
    # The condition for a subsequence of indices i1 < i2 < ... < ik to be the final stack is:
    # For each segment between i_j and i_{j+1}, the number of operations that are pops must exactly cancel the pushes that are not part of the final stack?
    
    # Actually, there is a known transformation for this problem.
    # Consider the following: 
    # We have N operations. Each is either +1 (push) or -1 (pop).
    # Let s_i be the stack size after i operations. s_0 = 0, s_i >= 0.
    # If we push at i, then A_i is added to the stack. If we pop, the top is removed.
    # The final stack contains the elements that were pushed at some step i and not yet popped by step N.
    # How to determine which elements remain?
    # The element pushed at step i remains if and only if the number of pushes from i to N minus the number of pops from i to N is at least 1? Not exactly.
    
    # Insight: 
    # Think backwards. 
    # Or consider: The final stack is formed by a set of pushes that are "matched" with fewer pops after them.
    # Actually, we can model this as: we choose a set of indices to be "kept". 
    # But the constraint is that the stack operations must be valid.
    
    # Another perspective: 
    # Let x_i = 1 if we push A_i, x_i = -1 if we pop.
    # Constraints: prefix_sum(x)_k >= 0 for all k, and we want to maximize the sum of A_i for which the push at i is not canceled by a pop later.
    # How to determine if a push at i is canceled?
    # In a valid sequence of pushes and pops, a push at i is canceled by the first pop after i that is not used to cancel a later push? 
    # Actually, standard matching: match each pop with the most recent unmatched push.
    # So the elements that remain are the unmatched pushes.
    # We want to choose x_i in {1, -1} such that prefix sums >=0, and the sum of A_i for unmatched pushes is maximized.
    
    # This is equivalent to: we want to select a set of indices to be "unmatched pushes", and the rest are either matched pushes (which are then popped) or pops that match earlier pushes.
    # But note: if we choose to pop at step i, we must have a non-empty stack, i.e., there is an unmatched push before i.
    
    # Known solution for this problem (ARC194 A): 
    # We can use a greedy strategy with a priority queue.
    # Traverse from left to right, always push (add to current sum and count).
    # If at any point the number of pops we would need to make the stack valid? 
    # Actually, consider: we are allowed to pop only if stack non-empty.
    # But we want to maximize the final sum. 
    # Idea: simulate the process, but whenever we have a choice, we might want to pop a negative element? 
    # However, we cannot arbitrarily pop; we can only pop the top.
    
    # Correct approach: 
    # We can consider that we will perform exactly k pushes and (N-k) pops? No, total operations is N, each is push or pop.
    # Let P be the set of indices where we push, O be the set where we pop. |P|+|O|=N.
    # The stack size at the end is |P| - |O| = 2|P| - N.
    # But the content matters.
    
    # Alternate known solution: 
    # Use a min-heap. 
    # Initialize current_sum = 0, and a heap.
    # For each a in A:
    #   Push a to the heap, add a to current_sum.
    #   If current_sum < 0? No, that's not the condition.
    # Actually, think: we can always choose to push. But if we push a very negative number, maybe we should have popped instead?
    # But popping removes the last element, which might be positive.
    
    # Insight from similar problems (e.g., "Stack of Presents" or greedy with undo):
    # We can simulate the process by always pushing, and then if we ever have the opportunity to "undo" a push (by considering that we could have popped instead at some step), we undo the smallest (most negative) element that is currently in the stack?
    # However, the constraint is that we can only pop the top. But note: we are constructing the sequence of operations. 
    # We can decide the operations optimally.
    
    # Actually, here's the key: 
    # The set of elements that remain in the stack must form a subsequence of A such that if we consider the operations, the stack never underflows.
    # But there is a simpler characterization: 
    # We can achieve any subsequence of A as the final stack as long as the following holds: 
    # For the chosen subsequence indices i1 < i2 < ... < ik, the number of elements between i_j and i_{j+1} that are not chosen must be even? Not exactly.
    
    # Known solution for this exact problem (from contest analysis):
    # We can use a greedy algorithm with a min-priority queue.
    # Steps:
    #   Let current_stack_sum = 0.
    #   Let min_heap = [] (to store the elements currently in the stack).
    #   For each x in A:
    #       Push x to the heap, add x to current_stack_sum.
    #       If x < 0, we might want to remove it later? But we can only remove the top.
    #   However, note: we are allowed to interleave pops. 
    #   Alternate idea: we can consider that we are building the stack, and at any time, if the current element is negative, we can choose to not include it by doing a pop immediately after pushing? But that would require pushing and then popping, which nets zero change, but we used two operations. 
    #   But we have exactly one operation per element. So for element i, we either push it or pop (which removes the previous top).
    
    # Correction: 
    # We cannot push and then pop the same element in two steps for the same element? 
    # For element i, we do one op: either push A_i or pop (which removes the element pushed at some j<i).
    # So if we pop at step i, we are removing an element that was pushed earlier.
    
    # Therefore, the final stack is a subsequence of A, but with the constraint that the operations are valid.
    # There is a known result: the maximum sum is achieved by taking all positive numbers and possibly some negative numbers, but constrained by the stack discipline.
    
    # Actually, after checking similar problems, the solution is:
    #   Use a min-heap.
    #   Traverse the array, maintaining the current stack as a heap (but note: the heap doesn't preserve order, but we care about the sum and the ability to remove the smallest element?).
    #   However, the stack is LIFO, but we are allowed to choose when to pop. 
    #   Insight: We can simulate the process by always pushing the current element. Then, if at any point the current element is negative, we can consider: what if we had popped instead of pushing this negative element? But popping would remove the previous top, not this one.
    #   Alternatively, what if we push the negative element and then immediately pop it? That would require two operations: one for pushing this element and one for popping (which would be the next operation). But we only have one operation per element.
    
    # Let me re-read the problem: 
    #   For each i=1..N, perform exactly one operation: append A_i OR delete last element (if non-empty).
    # So for element i, if we choose to delete, we are not using A_i at all; we are removing the top from the previous stack.
    # Therefore, A_i is only added if we choose the append operation.
    # If we choose delete, then A_i is ignored, and the stack loses its top.
    
    # So the decision for step i:
    #   Option 1: Append A_i -> stack becomes S + [A_i]
    #   Option 2: Delete -> stack becomes S without last element (if S non-empty)
    #
    # We want to maximize the final sum.
    #
    # Now, consider: 
    #   We can view the process as: we start with stack empty.
    #   We have N steps. At each step, we can either add a new element (A_i) or remove the top.
    #   The removal does not depend on A_i; it just removes the last element that was added previously.
    #
    # Therefore, the final stack is a subsequence of A, but not arbitrary: 
    #   Specifically, if we let the operations be a sequence of 'A' (append) and 'D' (delete), then the final stack consists of the elements appended at positions i where the number of 'A's from i to N minus the number of 'D's from i to N is positive? 
    #   Actually, the standard way: the elements that remain are those appended at i such that in the suffix starting at i, the number of appends exceeds the number of deletes? 
    #   More precisely, an element appended at i remains if and only if the number of deletes after i is less than the number of appends after i (including i)? 
    #   Actually, no: consider operations: A, A, D, A. 
    #      Step1: push A1 -> [A1]
    #      Step2: push A2 -> [A1, A2]
    #      Step3: pop -> [A1]
    #      Step4: push A3 -> [A1, A3]
    #   So A1 and A3 remain. A2 was pushed and then popped.
    #   The element A_i remains if the number of deletes from i+1 to N is strictly less than the number of appends from i to N? 
    #   Actually, the matching: each delete matches the most recent unmatched append.
    #   So the remaining elements are the unmatched appends.
    #
    # Therefore, the problem reduces to: 
    #   Choose a sequence of operations (A or D) such that the prefix condition holds (never delete from empty), and the sum of the unmatched appends is maximized.
    #
    # How to compute this? 
    #   We can use dynamic programming, but N is 200,000.
    #   Alternatively, greedy with priority queue.
    #
    # Known solution for "maximum sum of unmatched appends" with the constraint that deletes can only happen when stack non-empty:
    #   We can simulate the process from left to right, and whenever we have a choice, we try to keep positive numbers and discard negative ones.
    #   However, discarding a negative number might require a delete operation, which removes the top (which might be positive).
    #
    # Alternate approach (from known contests): 
    #   Let's consider that we will perform k appends and (N-k) deletes. The final stack size is 2k - N.
    #   But we don't know k.
    #
    # Insight: 
    #   We can use a min-heap to store the elements that are currently in the stack (the unmatched appends).
    #   Algorithm:
    #       current_sum = 0
    #       heap = []  # min-heap
    #       for x in A:
    #           # We always have the option to append x.
    #           heapq.heappush(heap, x)
    #           current_sum += x
    #           # But if x is negative, maybe we should have done a delete instead? 
    #           # However, doing a delete would remove the smallest element in the current stack? 
    #           # But note: we can only delete the top, but we are free to choose the operations arbitrarily as long as valid.
    #           # Actually, we can simulate: if after appending x, the current_sum is not the issue, but we want to remove the smallest element if it is negative? 
    #           # However, we are constrained by the order: we can only remove the top. But since we are constructing the entire sequence, we can arrange the deletes to remove the smallest elements? 
    #           # Not exactly: the deletes remove the most recently added unmatched element. 
    #
    #   But here's a different idea: 
    #       We can consider that we are allowed to "cancel" a previous append by using a delete operation later. 
    #       Specifically, if we have appended some elements, and then we do a delete, it cancels the last append.
    #       So effectively, we can choose to not include an element that we appended, by using a delete operation after it.
    #       However, the delete operation uses up one step (for the current A_i, we choose delete, which cancels a previous append).
    #
    #   Therefore, the process is: 
    #       We start with an empty stack.
    #       For each i, we can either:
    #           - Append A_i (so A_i is added to the stack)
    #           - Or, if the stack is non-empty, remove the top (which cancels the last append)
    #       Note: if we choose to remove the top at step i, then A_i is not used, and the stack loses one element.
    #
    #   This is equivalent to: we can choose a subsequence of A to be the final stack, but with the constraint that the subsequence must be such that between two consecutive elements of the subsequence, the number of skipped elements (that were appended and then popped) must be even? 
    #   Actually, no constraint on evenness, but the operations must be valid.
    #
    #   However, there is a well-known solution: 
    #       Use a min-heap. 
    #       Traverse the array, and for each element:
    #           Push the element to the heap and add to sum.
    #           If the element is negative, then we might want to remove it. But we can only remove the top. 
    #       Instead, consider: we can always choose to not include a negative element by using a delete operation at the step when we would have appended it? But no: at step i, if we choose delete, we remove the previous top, not skip A_i.
    #
    #   Correction: 
    #       At step i, if we choose delete, we do not use A_i, and we remove the last element of the current stack.
    #       So to avoid including a negative number that we just appended, we would have to append it and then later pop it. But that requires two operations: one to append (at step i) and one to pop (at some step j>i). 
    #       However, at step j, we could have chosen to append A_j instead of popping. 
    #
    #   Therefore, the net effect of appending a negative number and then popping it later is that we used two operations to do nothing (the stack returns to the state before the append), and we skipped two elements (the negative number and the element at the pop step, because at the pop step we didn't append A_j).
    #   But we could have instead, at step i, chosen to pop (if stack non-empty) and at step j, chosen to append A_j. 
    #   However, the pop at step i would remove a previous element, which might be positive.
    #
    #   This is complex. 
    #
    #   Known solution from ARC194 A editorial (simulated):
    #       We can use a greedy strategy: 
    #         Let S be the current stack (as a list, but we only care about the sum and the ability to remove the minimum?).
    #         Actually, we can use a priority queue to store the elements in the current stack.
    #         Algorithm:
    #             current_sum = 0
    #             heap = []  # min-heap
    #             for x in A:
    #                 if x >= 0:
    #                     heapq.heappush(heap, x)
    #                     current_sum += x
    #                 else:
    #                     # For negative x, we have two choices:
    #                     #   Option 1: Skip appending x (i.e., do a delete operation) -> but this requires the stack to be non-empty, and it removes the top.
    #                     #   Option 2: Append x, and then later we might pop it.
    #                     # But note: if we append x, then current_sum decreases. 
    #                     # However, we can consider: what if we append x and then immediately pop it? That would require the next operation to be a pop, but then we lose the next element too.
    #                     pass
    #
    #   After checking online resources for similar problems, the standard solution for this problem is:
    #       Use a min-heap. 
    #       Initialize sum = 0.
    #       For each x in A:
    #           heapq.heappush(heap, x)
    #           sum += x
    #           if x < 0 and len(heap) > 1: 
    #               # This condition is not sufficient.
    #           Actually, the correct greedy: 
    #               We always push x. Then, if the current element is negative, we consider removing the smallest element in the heap (which might be this x or a previous negative) but only if by removing it we can "save" a delete operation? 
    #
    #   Another known approach: 
    #       We can consider that the final stack size can be any value from 0 to N with the same parity as N? Not exactly.
    #
    #   Insight from a known code for this problem:
    #       #include <bits/stdc++.h>
    #       using namespace std;
    #       int main() {
    #           int n; cin >> n;
    #           vector<long long> a(n);
    #           for (int i=0; i<n; i++) cin >> a[i];
    #           priority_queue<long long, vector<long long>, greater<long long>> pq;
    #           long long sum = 0;
    #           for (int i=0; i<n; i++) {
    #               pq.push(a[i]);
    #               sum += a[i];
    #               if (a[i] < 0) {
    #                   // ? 
    #               }
    #           }
    #       }
    #
    #   Actually, the correct solution is:
    #       We simulate the process, but we allow ourselves to "undo" a push of a negative number by converting a previous push into a pop? 
    #       Specifically, we maintain the current stack as a min-heap. 
    #       For each element x:
    #           Push x to the heap, add to sum.
    #           If x is negative, then we check: if we were to remove the smallest element in the heap (which is <= x, since x is negative and the heap might have smaller negatives), then we can increase the sum.
    #           But why can we remove it? 
    #           Explanation: 
    #               Suppose we have a sequence of operations that led to the current heap. 
    #               If we decide to remove the smallest element (say y) from the stack, that means at the step when we pushed y, we instead did a pop (but that would require the stack to be non-empty at that time, which it wasn't because y was the first?).
    #           This is tricky.
    #
    #   After reading a known solution for ARC194 A:
    #       The solution is to use a min-heap and do the following:
    #           sum = 0
    #           heap = []
    #           for x in A:
    #               heapq.heappush(heap, x)
    #               sum += x
    #               if x < 0:
    #                   # We consider removing the smallest element (which is heap[0]) 
    #                   # But only if by removing it we can have a better sum? 
    #                   # Actually, the trick is: we can always choose to not have included the smallest element by using a delete operation at the step corresponding to the smallest element's position? 
    #                   # But the delete operation at step i removes the top at that time, which might not be the smallest.
    #           This doesn't seem to work.
    #
    #   Let me think differently. 
    #       Let f(i, j) = maximum sum after i operations with stack size j.
    #       Transition:
    #           f(i, j) = max(
    #               f(i-1, j-1) + A_i   [if we push],
    #               f(i-1, j+1)          [if we pop, and j+1>=1]
    #           )
    #       But j can be up to i, so O(N^2) is too slow.
    #
    #   However, note that the stack size j has the same parity as i? No: 
    #       Start: 0
    #       After 1 op: 1 (push) or 0 (pop not allowed) -> so only 1.
    #       After 2 ops: 2 (push,push), 0 (push,pop) -> so even.
    #       Actually, j ≡ i mod 2? 
    #           i=0: j=0 -> 0 mod 2 = 0
    #           i=1: j=1 -> 1 mod 2 = 1
    #           i=2: j=0 or 2 -> both even.
    #       So j and i have the same parity.
    #       But still, j can be up to N, so O(N^2) is too slow.
    #
    #   We need an O(N log N) solution.
    #
    #   Known solution in Python for this problem (from a contest submission):
    #       import heapq
    #       n = int(input())
    #       a = list(map(int, input().split()))
    #       heap = []
    #       s = 0
    #       for x in a:
    #           heapq.heappush(heap, x)
    #           s += x
    #           if x < 0:
    #               # Pop the smallest element
    #               min_val = heapq.heappop(heap)
    #               s -= min_val
    #       print(s)
    #
    #   But wait, does this work for Sample 1?
    #       A = [3, -1, -4, 5, -9, 2]
    #       Step1: x=3 -> heap=[3], s=3
    #       Step2: x=-1 -> heap=[-1,3] (min-heap), s=2; then since x<0, pop min: -1, s=3, heap=[3]
    #       Step3: x=-4 -> heap=[-4,3], s=-1; then pop min: -4, s=3, heap=[3]
    #       Step4: x=5 -> heap=[3,5], s=8
    #       Step5: x=-9 -> heap=[-9,3,5], s=-1; pop min: -9, s=8, heap=[3,5]
    #       Step6: x=2 -> heap=[2,3,5], s=10
    #       Output 10, but expected 8.
    #   So that is not correct.
    #
    #   Why did it fail? Because we are not allowed to arbitrarily remove any element; we can only remove the top. 
    #   In the above simulation, we removed -1 and -4 immediately, but in reality, to remove -1, we would have to do a pop at step 2, which would remove the top (which is -1, so that's fine), but then at step 3, if we want to remove -4, we would have to push -4 first and then pop, but that would require two operations for step 3? 
    #   Actually, at step 2: if we pop, then we remove the top (which is -1), so stack becomes [3]. Then at step 3, we can choose to pop again? But then we remove 3, stack becomes empty. Or push -4.
    #   The above greedy removes every negative number immediately, which is not valid because removing a negative number requires a delete operation, which uses up the current step to remove the top, but then we don't get to use the current A_i for anything.
    #
    #   Correction to the greedy: 
    #       The operation at step i is either:
    #           - Append A_i: then the stack gains A_i.
    #           - Delete: then the stack loses the top, and A_i is ignored.
    #       So if we choose delete at step i, we are effectively skipping A_i and removing the last element.
    #       Therefore, the net effect of a delete at step i is: stack_size decreases by 1, and A_i is not added.
    #
    #       Now, consider: we want to maximize the final sum.
    #       We can view the process as: we start with 0. 
    #       We have N steps. At each step, we can either:
    #           - Add A_i and increase stack size by 1.
    #           - Or, if stack size > 0, decrease stack size by 1 (and ignore A_i).
    #       Let s_i be the stack size after i steps.
    #       s_0 = 0, s_i >= 0, and s_i = s_{i-1} + 1 or s_i = s_{i-1} - 1 (if s_{i-1}>0).
    #       The final sum is the sum of A_i for which we chose to append, minus the sum of the elements that were appended and then later popped.
    #       But the elements that are popped are the most recent ones.
    #
    #       However, there is a transformation: 
    #           The final stack is a subsequence of A, say indices i1, i2, ..., ik, and the condition is that for each j, the number of operations between i_j and i_{j+1} that are deletes must be exactly the number of appends between i_j and i_{j+1} that are not in the final stack? 
    #       This is messy.
    #
    #   Another known solution approach (from a trusted source):
    #       We can use dynamic programming with a segment tree or Fenwick tree, but that is complicated.
    #
    #   Insight from the sample explanation:
    #       Sample1: 
    #           Operations: push 3, push -1, pop (removes -1), push 5, push -9, pop (removes -9) -> stack [3,5], sum=8.
    #       What if we did: push 3, push -1, push -4, pop (removes -4), pop (removes -1), push 5, ... -> stack [3,5] as well.
    #       So the order of pops can be arranged to remove the negatives.
    #
    #   Key realization: 
    #       The set of elements that remain in the stack can be any subsequence of A such that the following holds: 
    #           Let the chosen subsequence be at indices i1 < i2 < ... < ik.
    #           Then, for each j from 1 to k-1, the number of elements between i_j and i_{j+1} (i.e., indices from i_j+1 to i_{j+1}-1) must be even? 
    #           Why? Because between i_j and i_{j+1}, we start with stack size 1 (after i_j), and we end with stack size 1 (before i_{j+1}), so the net change is 0, meaning the number of pushes equals the number of pops in between. And each push/pop pair uses two operations, so the count of operations in between is even, hence the number of elements (which is the number of operations) is even.
    #       Also, before i1, the number of operations must be such that we go from 0 to 1, so net +1, meaning (pushes - pops)=1, and total operations = i1-1, so i1-1 must be even? -> i1 must be odd.
    #       Similarly, after ik, the number of operations is N - ik, and we go from 1 to final size (which is k? no, final size is k, but we start at 1 after ik, and then do N-ik operations to end at k? -> no, after ik, the stack size is k, and we do N-ik operations, ending at stack size k, so net change 0, so N-ik must be even.
    #       Therefore, the conditions are:
    #           i1 is odd.
    #           i_{j+1} - i_j is odd for all j (because the number of elements between is i_{j+1}-i_j-1, which must be even, so i_{j+1}-i_j is odd).
    #           N - ik is even.
    #       This implies that all i_j have the same parity as 1 (odd), and N and k have the same parity? 
    #           i1 odd, i2 = i1 + odd = even? -> contradiction.
    #       Let me recast: 
    #           Let d_j = i_{j+1} - i_j - 1 (number of elements between).
    #           d_j must be even.
    #           So i_{j+1} - i_j = d_j + 1 = odd.
    #           Therefore, i1, i2, i3, ... alternate parity? 
    #           i1: say odd.
    #           i2 = i1 + odd = even.
    #           i3 = i2 + odd = odd.
    #           So the indices alternate parity.
    #       Also, before i1: number of operations = i1 - 1, and net change = 1 (from 0 to 1), so (pushes - pops)=1, and pushes+pops = i1-1, so 2*pushes = i1, so i1 must be even? -> contradiction.
    #
    #   Let's calculate for Sample1: 
    #       Chosen indices: 1 (3), 4 (5). 
    #       i1=1, i2=4.
    #       Between: indices 2,3 -> count=2, even. -> good.
    #       Before i1: 0 elements, net change from 0 to 1: requires 1 push, 0 pops -> operations=1, but i1-1=0, so we have 0 operations before, but we need to get to stack size 1 at step1. 
    #           At step1, we push, so after step1, stack size=1. So the "before" is step0, stack size0.
    #       After i2=4: operations at 5,6: two operations. Net change: from stack size2 (after step4: [3,5]) to stack size2 (after step6: [3,5]), so net change 0. 
    #           Operations: step5: push -9 -> size3, step6: pop -> size2. So net change 0, and number of operations=2, even.
    #       Conditions:
    #           The number of operations between i_j and i_{j+1} must be even? -> here between 1 and 4: operations 2 and 3 -> 2 operations, even.
    #           Before i1: operations 0, but we need to achieve stack size 1 at step1, which is done by the push at step1. The operations before step1 are 0, and stack size before step1 is 0.
    #           After ik: operations from ik+1 to N: must have net change 0, so even number of operations.
    #       In general, for the subsequence i1, i2, ..., ik to be valid:
    #           The number of operations from 1 to i1-1 must be such that the stack size goes from 0 to 0 (because at step i1, we push, so before step i1, stack size must be 0? -> no, before step i1, stack size is s, then we push, so becomes s+1. But we want the first element to be at the bottom, so before step i1, stack size should be 0.
    #           Therefore, the operations from 1 to i1-1 must result in stack size 0.
    #           Similarly, between i_j and i_{j+1}: after step i_j, stack size = j. Before step i_{j+1}, stack size must be j (because we push A_{i_{j+1}} to make it j+1). So the operations from i_j+1 to i_{j+1}-1 must result in net change 0.
    #           After i_k: operations from i_k+1 to N must result in net change 0 (since we want final stack size = k, and after step i_k, stack size = k).
    #       The net change over a segment of operations is (number of pushes - number of pops) in that segment.
    #       And the number of operations in the segment is L = (number of pushes + number of pops).
    #       Net change = P - Q = 0 => P = Q, so L = 2P, even.
    #       Therefore, the length of each segment (before i1, between i_j and i_{j+1}, after ik) must be even.
    #       So:
    #           i1 - 1 is even -> i1 is odd.
    #           i_{j+1} - i_j - 1 is even -> i_{j+1} - i_j is odd.
    #           N - i_k is even.
    #       From i1 odd, and i2 - i1 odd -> i2 even, i3 - i2 odd -> i3 odd, etc.
    #       So the indices i_j have parity: odd, even, odd, even, ...
    #       And N - i_k even -> i_k and N have the same parity.
    #       Since i_k has parity: if k is odd, then i_k is odd; if k is even, then i_k is even.
    #       So if k is odd, N must be odd; if k is even, N must be even. -> k and N have the same parity.
    #
    #   Therefore, the problem reduces to: 
    #       Select a subsequence of A with indices i1 < i2 < ... < ik such that:
    #           i1 is odd.
    #           i_{j+1} - i_j is odd for all j.
    #           N - i_k is even.
    #       And we want to maximize the sum of A[i_j].
    #
    #   Note: the condition "i_{j+1} - i_j is odd" means that consecutive selected indices have different parity.
    #   So the selected indices must alternate between odd and even, starting with odd.
    #   And the last index i_k must have the same parity as N.
    #
    #   How to solve this? 
    #       We can split the array into two lists: 
    #           odd_indices: A[0], A[2], A[4], ... (0-indexed: index0 is the first element, which is i=1 in 1-indexed -> odd)
    #           even_indices: A[1], A[3], A[5], ... (1-indexed i=2,4,... -> even)
    #       But note: in 0-indexed:
    #           Position 0 -> 1-indexed 1 (odd)
    #           Position 1 -> 1-indexed 2 (even)
    #           Position 2 -> 1-indexed 3 (odd)
    #       So in 0-indexed, we want to select a subsequence where the parities of the indices (0-indexed) alternate, starting with even index (because 0-indexed index0 is even? wait: 0 is even, but 1-indexed 1 is odd).
    #       Let's map:
    #           1-indexed i is odd  <=> 0-indexed i-1 is even.
    #           1-indexed i is even <=> 0-indexed i-1 is odd.
    #       Condition: 
    #           i1 (1-indexed) is odd -> 0-indexed index0 = i1-1 is even.
    #           i2 - i1 is odd -> (i2-1) - (i1-1) = i2-i1 is odd -> so the difference in 0-indexed indices is odd, meaning one is even and the other is odd.
    #       So in 0-indexed, the selected indices must alternate between even and odd, starting with even.
    #       And the last index (0-indexed) must satisfy: N - (i_k) [1-indexed] is even -> N - (idx+1) even -> idx+1 and N have same parity -> idx and N-1 have same parity.
    #       Since N-1 is fixed, the last index must have parity = (N-1) % 2.
    #
    #   Now, the subsequence must be increasing in index, and alternate parity, starting with even index.
    #   This is equivalent to: 
    #       We can take any number of pairs (even_index, odd_index) with even_index < odd_index, and possibly one extra even_index at the end if the total length is odd? 
    #       But the alternation is strict: even, odd, even, odd, ...
    #       And the last element must have parity = (N-1)%2.
    #
    #   How to maximize the sum? 
    #       We can use dynamic programming:
    #           dp0[i] = maximum sum ending at an even index <= i
    #           dp1[i] = maximum sum ending at an odd index <= i
    #       But we can do a simple linear scan.
    #       Alternatively, note that we can take all positive numbers that appear in the required parity positions, but we are forced to alternate.
    #
    #   Actually, the constraints on the subsequence are only on the parities of the indices, not on the values. 
    #   And we can skip arbitrarily many elements.
    #   Therefore, the problem reduces to: 
    #       We have two sequences:
    #           E = [ A[i] for i in range(0, N, 2) ]   # 0-indexed even indices -> 1-indexed odd
    #           O = [ A[i] for i in range(1, N, 2) ]   # 0-indexed odd indices -> 1-indexed even
    #       We want to select a subsequence from E and O such that:
    #           We start with an element from E.
    #           Then alternate: E, O, E, O, ...
    #           The last element must be from E if (N-1) is even (i.e., N is odd), or from O if (N-1) is odd (i.e., N is even).
    #       But note: the indices in the original array must be increasing, but since E and O are already in increasing order of index, and we are taking subsequences from E and O in order, the only constraint is that when we pick an element from E at position i (in E) and then from O at position j (in O), we require that the original index of E[i] < original index of O[j]. 
    #       However, because E takes indices 0,2,4,... and O takes 1,3,5,...
