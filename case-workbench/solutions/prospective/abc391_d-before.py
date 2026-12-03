```python
import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N = int(next(iterator))
    W = int(next(iterator))
    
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
    cols = [[] for _ in range(W + 1)]
    for x, y, idx in blocks:
        cols[x].append((y, idx))
    
    # Sort each column by height (ascending)
    for x in range(1, W + 1):
        cols[x].sort(key=lambda p: p[0])
    
    # Precompute removal times for each block
    # We simulate the process column by column, but we need to handle the global "full row" removal.
    # However, note that blocks only move down if the space below is empty.
    # The key observation: Blocks in a column behave like a stack. 
    # When the bottom row (row 1) is full, all blocks in row 1 are removed simultaneously.
    # Then blocks above fall down.
    
    # Let's reframe: Instead of simulating time step by step (which is too slow),
    # we can compute for each block the time it reaches row 1, and then how many full-row clears happen before it disappears.
    
    # Actually, a better approach:
    # For each column, the blocks will eventually form a contiguous stack at the bottom.
    # The time when a block reaches the bottom of its column (row 1) depends on the initial gaps.
    # But the removal happens only when ALL columns have a block in row 1.
    
    # Alternate Insight:
    # Consider the system state. The blocks fall until they hit another block or the bottom.
    # The removal event happens at integer times t if at time t (after falling) every column has a block in row 1.
    # When removal happens, all blocks in row 1 vanish. Then the blocks above fall instantly? 
    # No, the problem says: "At times t=1,2,...: first check if bottom row is full -> remove; then move blocks down one step if possible."
    # So the sequence at time t:
    #   1. If all columns have a block at row 1, remove those blocks.
    #   2. Then, for each block from bottom to top, if the cell below is empty, move down.
    #
    # This means after removal, there might be gaps, and then blocks fall one step.
    #
    # Important: A block disappears only when it is in row 1 AND the entire bottom row is filled at some time t.
    #
    # How to compute disappearance time for each block?
    # Let's track for each column the "timeline" of blocks reaching row 1.
    # But the removal events are synchronized across columns.
    
    # Let's define for each block i:
    #   base_time[i]: the time when this block would reach row 1 if there were no removals.
    #   However, removals cause blocks above to fall faster? Actually, no: removals create space, so blocks above fall earlier.
    #
    # Actually, the process is equivalent to: 
    #   The blocks in each column form a queue. The head of the queue (lowest block) moves down until it hits row 1.
    #   Once in row 1, it stays there until a global removal event.
    #   A removal event occurs at time t if at the start of time t (before moving) every column has a block in row 1.
    #   But note: the rule says "If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed." 
    #   This check happens at the beginning of time t, BEFORE moving blocks down.
    #
    # So the state at the beginning of time t (before any action at time t) is what matters for removal.
    # Then, after removal, blocks move down one step (if possible).
    #
    # Therefore, a block that is in row 1 at the beginning of time t will be removed if all columns have a block in row 1 at that moment.
    #
    # How to simulate without TLE?
    # Note: T can be up to 1e9, but N, Q up to 2e5.
    #
    # Observation: The number of removal events cannot exceed N (since each removal removes at least W blocks, and total blocks is N).
    # Actually, worst-case W=1, then up to N removals. So at most N removal events.
    #
    # We can simulate the process event-by-event (only at times when something changes: either a block reaches row 1, or a removal happens).
    #
    # Steps:
    #   For each column, we know the initial positions. We can compute the time when each block in that column reaches row 1, assuming no removals.
    #   But removals affect the timing: when a removal happens, the block in row 1 is gone, and the next block in the column falls into row 1 earlier.
    #
    # Let's maintain for each column:
    #   a list of blocks (sorted by initial height, ascending)
    #   the current "effective" height of the bottom of the stack in that column? 
    #
    # Alternatively, think of each column as having a "delay" caused by the blocks above.
    # Without removals, the k-th block from the bottom in a column (0-indexed) would reach row 1 at time: (initial_height_of_kth_block - 1) - k.
    # Why? Because the bottom block (k=0) takes (y0-1) steps to reach row 1.
    # The next block (k=1) starts at y1, but must wait for the block below to move? Actually, they move simultaneously? 
    # But the rule: "in order from bottom to top" -> so the bottom block moves first, then the one above, etc.
    # However, if there is a gap, the upper block can move multiple times? But per time step, each block moves at most once.
    #
    # Actually, in a single column without interactions from other columns (and without removals), the blocks will form a contiguous stack at the bottom.
    # The time for the k-th block (from bottom, 0-indexed) to reach row (k+1) is: max(0, initial_y_k - (k+1))? 
    # But they move one step per time unit if the space below is free.
    #
    # In a single column, the blocks will settle such that the k-th block (0-indexed from bottom) ends up at row k+1.
    # The time when the k-th block reaches row k+1 is: initial_y_k - (k+1) ??? Not exactly, because they move simultaneously in a chain.
    #
    # Actually, in a single column, the movement is: at each time step, every block that has an empty space below moves down.
    # This is equivalent to: the block initially at height y will end up at height (its rank in the column) after sufficient time.
    # The time it takes for the block to reach its final position (relative to the column) is determined by the initial gaps.
    #
    # However, the interaction between columns is only via the global removal condition.
    #
    # Proposed solution:
    #   We note that the system evolves in phases between removal events.
    #   Between removals, the blocks fall independently per column (as if no other columns exist) until either:
    #       (a) a block in some column reaches row 1, or
    #       (b) we reach a time when all columns have a block in row 1 (triggering removal).
    #
    #   But actually, once a column has a block in row 1, it stays there until removal (because nothing can push it down further, and it won't move up).
    #   So the state of each column can be described by: 
    #       - the time when it first gets a block in row 1 (call this t_col[x])
    #       - then, after a removal, the next block in that column will fall to row 1 at some later time.
    #
    #   We can simulate the removal events:
    #       Let current_time = 0.
    #       For each column, we have a pointer to the next block that will become the bottom block (initially the lowest block).
    #       We compute for each column the time when the current bottom block reaches row 1 (if it hasn't already).
    #           time_to_reach_row1[col] = max(0, initial_y - 1 - (number of blocks already removed in this col))? 
    #       Actually, if a column has blocks at [y0, y1, y2, ...] (sorted), and we have already removed k blocks from this column,
    #       then the next block (the k-th block, 0-indexed) is initially at y_k.
    #       How long does it take for this block to reach row 1? 
    #           It must fall (y_k - 1) steps, but it is blocked by the blocks below? 
    #       However, the blocks below have been removed! So actually, after k removals, the next block is now the lowest, and it falls freely? 
    #       But wait: when a block is removed, the block above it doesn't instantly fall; it falls one step per time unit.
    #
    #   Correction: After a removal event at time T, the blocks that were in row 1 are gone. Then, at the same time step T, the blocks above move down one step (if the space below is empty). 
    #   But note: the removal happens at the beginning of time T, then the movement happens during time T. 
    #   So at the end of time T (i.e., at time T+0.5), the blocks that were in row 2 are now in row 1? 
    #   However, the query asks for existence at time T_j+0.5, which is after the movement of time T_j but before time T_j+1.
    #
    #   Let's clarify the timeline with an example from Sample 1:
    #       Initial: 
    #           col1: [1, 2]  -> blocks at (1,1) and (1,2)
    #           col2: [2, 3]  -> blocks at (2,2) and (2,3)  [Note: sample input: (2,2) and (2,3) but also (3,2) and (2,3) wait]
    #       Actually sample input: 
    #           5 3
    #           1 1 -> block1
    #           1 2 -> block2
    #           2 2 -> block3
    #           3 2 -> block4
    #           2 3 -> block5
    #       So:
    #           col1: [1, 2]  (block1 at y=1, block2 at y=2)
    #           col2: [2, 3]  (block3 at y=2, block5 at y=3)
    #           col3: [2]     (block4 at y=2)
    #
    #       Time 0: state as above.
    #       Time 1:
    #           Step 1: Check bottom row (row1): 
    #               col1: has block (block1), col2: no block (lowest is at y=2), col3: no block -> not full -> no removal.
    #           Step 2: Move blocks down (from bottom to top):
    #               col1: 
    #                   block1 (y=1): at bottom -> do nothing.
    #                   block2 (y=2): below is block1 -> do nothing.
    #               col2:
    #                   block3 (y=2): below is empty? -> move to y=1.
    #                   block5 (y=3): below was block3, but block3 moved? 
    #                       However, the rule: "in order from bottom to top". So we process block3 first: moves to y=1.
    #                       Then block5: now below (y=2) is empty? -> moves to y=2.
    #               col3:
    #                   block4 (y=2): below empty -> moves to y=1.
    #           After time1 movement: 
    #               col1: [1,2] -> unchanged
    #               col2: [1,2] (block3 at 1, block5 at 2)
    #               col3: [1] (block4 at 1)
    #           So at time 1.5: 
    #               block1: (1,1) -> exists
    #               block2: (1,2) -> exists
    #               block3: (2,1) -> exists
    #               block4: (3,1) -> exists
    #               block5: (2,2) -> exists
    #
    #       Time 2:
    #           Step 1: Check bottom row: 
    #               col1: block1 at 1, col2: block3 at 1, col3: block4 at 1 -> full! -> remove blocks 1,3,4.
    #           Step 2: Move blocks down:
    #               col1: 
    #                   block2 (was at y=2): below is now empty (since block1 removed) -> moves to y=1.
    #               col2:
    #                   block5 (was at y=2): below is empty -> moves to y=1.
    #               col3: no blocks left.
    #           After time2 movement: 
    #               col1: [1] (block2)
    #               col2: [1] (block5)
    #               col3: []
    #           At time 2.5: 
    #               block1: removed -> no
    #               block2: (1,1) -> yes
    #               block3: removed -> no
    #               block4: removed -> no
    #               block5: (2,1) -> yes
    #
    #       Time 3:
    #           Step 1: Check bottom row: col1 has block, col2 has block, col3 empty -> not full -> no removal.
    #           Step 2: Move blocks: 
    #               col1: block2 at 1 -> no move.
    #               col2: block5 at 1 -> no move.
    #           State unchanged.
    #
    #   So block3 (which was removed at time2) does not exist at time2.5 -> correct.
    #
    #   How to compute removal times for each block?
    #   We see that a block is removed at time t if:
    #       - At the beginning of time t, it is in row 1.
    #       - And every column has a block in row 1 at the beginning of time t.
    #
    #   We can simulate the removal events. The events occur at times when the last missing column gets a block in row 1.
    #
    #   Algorithm:
    #       Let's maintain:
    #         For each column x: 
    #             a list of blocks (initial y, original index) sorted by y.
    #             a pointer `ptr[x]` indicating the next block that will become the bottom block (initially 0).
    #             the time `ready_time[x]` when the current bottom block (blocks[x][ptr[x]]) will reach row 1, assuming no future removals affect it? 
    #                 But note: removals in other columns don't affect the falling in this column, except that when a removal happens, the block in row1 is gone and the next block starts falling from its current position (which might be above row1) at the next time step.
    #
    #       However, the falling within a column is independent of other columns until a removal event. And removal events are global.
    #
    #       We can use an event-based simulation:
    #         Events: 
    #           - A column becomes "ready" (has a block in row 1) at a certain time.
    #           - A removal event happens when all columns are ready.
    #
    #       Steps:
    #         current_time = 0
    #         For each column x, compute the time when the first block (lowest) reaches row 1, assuming no removals: 
    #             t0 = initial_y0 - 1   (because it starts at y0, needs to fall y0-1 steps)
    #         But wait: during the fall, if there are multiple blocks in the column, they might block each other? 
    #             Actually, in a single column, the blocks will form a contiguous stack. The lowest block reaches row 1 at time (y0-1).
    #             The next block (initially at y1) will reach row 2 at time (y1-2) ??? 
    #             However, they move simultaneously: the lowest block moves every step until it hits row1. The block above moves only if the space below is free. 
    #             In a single column, the k-th block (0-indexed from bottom) will reach row (k+1) at time: max(0, initial_y_k - (k+1))? 
    #             But actually, the entire stack settles such that the relative order is preserved and they become contiguous. 
    #             The time for the k-th block to reach row (k+1) is: initial_y_k - (k+1) if initial_y_k > k+1, else 0? 
    #             However, they start moving at time0. 
    #             Example: col with blocks at [2,3]: 
    #                 time0: [2,3]
    #                 time1: [1,2] -> so the bottom block (initially 2) reached row1 at time1 (which is 2-1=1), the top block (initially 3) reached row2 at time1 (which is 3-2=1).
    #             So the time for the k-th block to reach row (k+1) is: initial_y_k - (k+1) (if positive, else 0). But note: if initial_y_k <= k+1, then it's already in place? 
    #             However, the problem states initial positions are distinct and we start at time0. 
    #             Actually, the block doesn't need to move if it's already at the target? But the movement rule: if below is occupied, don't move. 
    #             So if the stack is already contiguous at the bottom, they don't move. 
    #             Therefore, the time when the k-th block reaches row (k+1) is: max(0, initial_y_k - (k+1)).
    #
    #         However, in our simulation, we care about when a block reaches row 1 (for the bottom block of the column). 
    #         For the first block (k=0): time = initial_y0 - 1.
    #         After a removal, the next block (k=1) becomes the new bottom. But at the time of removal, where is the k=1 block?
    #             Suppose removal happens at time T. At the beginning of time T, the bottom block (k=0) is at row1 and is removed.
    #             Then during time T, the block k=1 (which was at row2 at the beginning of time T) moves to row1.
    #             So at the end of time T, the new bottom block is at row1.
    #             Therefore, the next block becomes ready (at row1) at time T (immediately after the removal and movement).
    #
    #         So for a column, the timeline of having a block in row1:
    #             First block: ready at time t0 = initial_y0 - 1.
    #             Then, if a removal happens at time T (>= t0), the next block becomes ready at time T (because during time T, it falls from row2 to row1).
    #             Then, if another removal happens at time T2 (>= T), the next block becomes ready at time T2.
    #
    #         Therefore, for a column, the times when it has a block in row1 are:
    #             [t0, T1, T2, ...] where T1, T2, ... are the removal event times that occur after the previous block was removed.
    #
    #         Now, the removal events: 
    #             A removal event happens at time T if at the beginning of time T, every column has a block in row1.
    #             This means T must be >= the ready time of every column for their current bottom block.
    #             And T must be the smallest time such that for every column, the current bottom block has been ready since some time <= T, and hasn't been removed yet.
    #
    #         We can simulate:
    #             Let current_time = 0.
    #             For each column, let next_ready_time[x] = initial_y0 - 1 (for the first block).
    #             We maintain a min-heap of (next_ready_time[x], x) for all columns.
    #             Also, we need to know the maximum of the current ready times? Actually, the removal happens at T = max_x (current_ready_time[x]), but only if at time T, all columns are ready.
    #             However, the ready times might be updated as removals happen.
    #
    #         Alternate approach (known in similar problems): 
    #             The removal events occur at times: T_k = max( over columns x, (time when the k-th block in column x reaches row 1) )
    #             But note: the k-th block in column x reaches row 1 at time: 
    #                 t_{x,k} = (initial_y_{x,k} - 1) - (number of removals that occurred before this block became the bottom) ??? 
    #             Actually, after k removals, the (k)-th block (0-indexed) in column x becomes the bottom. And it reaches row 1 at time: 
    #                 base_time = initial_y_{x,k} - 1 - k?  -> No, because the removals happen at specific times and the block falls during the time steps.
    #
    #         Insight from known solutions to "Gravity" (ABC391 D): 
    #             For each block i, let r_i = the number of blocks initially below it in the same column.
    #             Then, the block i will be removed at time: T_remove = max(0, Y_i - 1 - r_i) + (the number of full-row clears that occur from time 0 up to the time when this block becomes the bottom)
    #             But the number of full-row clears is the same for all blocks that are removed in the same clear event.
    #
    #         Actually, we can compute for each column the sequence of times when a block becomes available at row 1 (ignoring the global synchronization). 
    #             For column x, with blocks sorted by y: y0, y1, y2, ... 
    #             The first block becomes available at row 1 at time: t0 = y0 - 1.
    #             The second block becomes available at row 1 at time: t1 = max(t0, y1 - 2) ??? 
    #                 Why y1-2? Because to get to row 1, it must fall (y1-1) steps, but it is blocked by the first block until the first block leaves row 1. 
    #                 However, the first block leaves row 1 only at a removal event. 
    #             This seems circular.
    #
    #         Known solution approach (from similar problems): 
    #             Let f(k) = the time of the k-th removal event (k starting from 1). 
    #             Then f(k) = max_{x} ( g(x, k) ), where g(x,k) is the time when the k-th block in column x (counting from bottom) would reach row 1 if there were k-1 removals already.
    #             And g(x,k) = (initial_y of the k-th block in col x) - 1 - (k-1) ??? 
    #                 But note: after k-1 removals, the k-th block has fallen (k-1) extra steps? 
    #                 Actually, the k-th block (0-indexed k) starts at y. To reach row 1, it needs to fall (y-1) steps. However, during the time when the blocks below it are being removed, it falls along with them? 
    #                 Specifically, each removal event allows the entire stack above to fall one extra step (because the bottom block is removed, so the one above falls into row1 immediately after the removal and the subsequent move).
    #                 But the movement is one step per time unit. 
    #
    #         Another known idea: 
    #             The time when the k-th removal event happens is: 
    #                 T_k = max_{x} ( h(x, k) )
    #             where h(x,k) = (the initial height of the k-th block in column x) - 1 - (k-1) 
    #             BUT: only if the column x has at least k blocks. If not, then we ignore that column? 
    #             However, if a column has fewer than k blocks, then at the k-th removal event, that column wouldn't have a block to remove? 
    #             But the removal event requires ALL columns to have a block in row 1. So if a column runs out of blocks, then no more removal events can happen.
    #
    #         Therefore, the total number of removal events is M = min_{x} (number of blocks in column x)? 
    #             No, actually: the removal event requires every column to have at least one block. So the number of removal events is the minimum over columns of the number of blocks in that column? 
    #             But wait: after some removals, a column might run out of blocks. Then no more removals. 
    #             So M = min_{x} (count[x]).
    #
    #         Then, the k-th removal event (for k=1..M) happens at time:
    #                 T_k = max_{x} ( Y_{x, k-1} - k )
    #             where Y_{x, k-1} is the initial height of the (k-1)-th block in column x (0-indexed, so the first block is k-1=0).
    #             Why Y_{x, k-1} - k?
    #                 Explanation: The k-th block from the bottom in column x (which is the (k-1)-th in 0-indexed list) must fall to row 1. 
    #                 Normally, without removals, it would take (Y_{x, k-1} - 1) steps to reach row 1, but it is blocked by the k-1 blocks below it. 
    #                 However, each of the k-1 removals effectively allows it to fall one extra step earlier? 
    #                 Actually, the block must fall (Y_{x, k-1} - 1) steps, but during the first (k-1) removal events, the blocks below it are removed, and each removal event happens at a time when the block has already fallen some amount.
    #
    #         Let's test with Sample 1:
    #             Columns:
    #                 col1: [1, 2] -> blocks: y0=1, y1=2
    #                 col2: [2, 3] -> blocks: y0=2, y1=3  [Note: the block at (2,2) and (2,3); but wait the input has (2,2) and (2,3) and also (3,2) -> col3: [2]]
    #                 col3: [2] -> blocks: y0=2
    #             M = min(2,2,1)=1. So only one removal event.
    #             k=1: 
    #                 col1: y0 - 1 = 1-1 = 0
    #                 col2: y0 - 1 = 2-1 = 1
    #                 col3: y0 - 1 = 2-1 = 1
    #                 T1 = max(0,1,1)=1 -> but in sample, removal happened at time2, not time1.
    #
    #         Why time2? 
    #             At time1: 
    #                 col1: block at row1 (from initial y=1: doesn't move) -> ready at time0? 
    #                 But our formula: for col1, y0=1 -> 1-1=0, meaning at time0 it is already at row1? 
    #                 However, the removal check happens at the beginning of time t (for t>=1). 
    #                 At time1 beginning: 
    #                     col1: block at row1 (since it started there and didn't move at time0? but time0 is initial, then time1 is the first step)
    #                 How do we account for the initial state?
    #
    #         Correction: 
    #             The block at initial y=1 is at row1 at time0. 
    #             The removal check happens at times t=1,2,... 
    #             So at time1 beginning, the block is still at row1.
    #             But in sample, at time1 beginning: 
    #                 col1: has block (from initial y=1)
    #                 col2: the block was at y=2, and during time1 it moves to y=1? -> but the movement happens AFTER the removal check.
    #             So at the beginning of time1, col2 block is still at y=2 -> not ready.
    #             Therefore, col2 becomes ready at the end of time1 (so at time1.5 it is at row1, but for the removal check at time2 beginning, it is ready).
    #
    #         How to compute the time when a column has a block at row1 at the beginning of time t?
    #             For the first block in col x (initial y0):
    #                 It reaches row1 at time: t_arrive = y0 - 1.
    #                 Then, it stays at row1 until a removal event.
    #                 So at the beginning of time t, it is at row1 if t > t_arrive? 
    #                 Actually, at time t_arrive+1 beginning: 
    #                     If t_arrive = 0 (y0=1), then at time1 beginning, it is at row1.
    #                     If t_arrive = 1 (y0=2), then at time1: 
    #                         beginning: at y=2 -> not row1.
    #                         then during time1, it moves to y=1 -> so at time2 beginning, it is at row1.
    #                 Therefore, the block is present at row1 at the beginning of time t for t >= t_arrive+1.
    #
    #         So the ready time for the purpose of removal check (which happens at integer times t>=1) is: t_ready = (y0 - 1) + 1 = y0.
    #         Then for the first removal event: T1 = max_x (y0_x) 
    #             Sample1: col1:1, col2:2, col3:2 -> T1=2 -> matches.
    #
    #         What about the second removal event? 
    #             After the first removal at time T1=2, the next block in each column (if exists) falls to row1 during time2, so at the beginning of time3, they are at row1? 
    #             But for col1: next block initial y=2. 
    #                 How long does it take to reach row1 after the first removal?
    #                 At time2 beginning: removal happens (block at row1 removed). Then during time2, the block that was at y=2 moves to y=1.
    #                 So at time3 beginning, it is at row1.
    #                 So ready time for the second block in col1: 3.
    #             Similarly, col2: next block initial y=3 -> at time2 beginning: it was at y=2 (because during time1 it moved from 3 to 2? wait no)
    #                 Let's trace col2 in sample1:
    #                     time0: [2,3] -> blockA at2, blockB at3.
    #                     time1: 
    #                         beginning: [2,3] -> not full (col3 not ready) -> no removal.
    #                         move: blockA moves to1, blockB moves to2.
    #                     time2 beginning: [1,2] -> full? col1:1, col2:1, col3:1 -> yes, removal: remove blockA (col2), block1 (col1), block4 (col3).
    #                         then move: blockB (was at2) moves to1.
    #                     time3 beginning: col2 has blockB at1.
    #                 So the second block in col2 is ready at time3.
    #             Formula for the k-th block (1-indexed k) in column x: 
    #                 ready_time = (initial_y of the (k-1)-th block) + (k-1) ??? 
    #                 For k=1: y0 + 0 = y0 -> matches (ready at time y0 for removal check at time y0? but we saw ready at time y0 for the check at time y0? 
    #                     However, in sample: col2 first block: y0=2 -> ready at time2, and removal happened at time2.
    #                 For k=2: y1 + 1 = 3+1=4? but we need 3.
    #
    #         Alternate formula: 
    #             The k-th block (0-indexed k) in column x becomes ready for removal check at time: 
    #                 t = (initial_y_k) + k 
    #             ? 
    #                 k=0: y0+0 = 2 -> matches col2 first block.
    #                 k=1: y1+1 = 3+1=4 -> but we need 3.
    #
    #         Let's think differently: 
    #             The time when the k-th block (0-indexed) in column x arrives at row1 (and thus is present at the beginning of the next time step) is:
    #                 arrival_time = initial_y_k - 1 - (number of removals that occurred while this block was waiting) 
    #             But the number of removals that occur before this block becomes the bottom is k (because k blocks below it are removed).
    #             And each removal event happens at a time that we denote T_1, T_2, ..., T_k.
    #             The block starts falling at time0, but is blocked until the block below is removed. 
    #             Actually, the block falls one step per time unit, except that when a removal happens, the block below vanishes and then the block falls an extra step in the same time unit? 
    #             No, the movement is one step per time unit regardless. The removal just clears the space so that in the next time unit the block can fall into row1.
    #
    #         Known solution from a contest (ABC391 D): 
    #             For each column, sort the blocks by y.
    #             Let M = min(len(col) for col in cols)
    #             For k in range(1, M+1):
    #                 T_k = max( col[k-1] + k - 1 for col in cols )   [where col[k-1] is the initial y of the (k-1)-th block in the column]
    #             Then, a block i (with initial y_i, and rank r_i in its column, 0-indexed from bottom) is removed at time:
    #                 if r_i < M: 
    #                     removal_time = T_{r_i+1} 
    #                 else:
    #                     never removed.
    #
    #         Test with sample1:
    #             col1: [1,2] -> k=1: 1+0=1; k=2: 2+1=3
    #             col2: [2,3] -> k=1: 2+0=2; k=2: 3+1=4
    #             col3: [2]   -> k=1: 2+0=2
    #             M = 1.
    #             T1 = max(1,2,2)=2.
    #             Blocks:
    #                 block1: col1, rank0 -> removed at T1=2.
    #                 block2: col1, rank1 -> but M=1, so rank1>=M -> never removed? 
    #                     However, in sample, block2 is not removed (it remains). Correct.
    #                 block3: col2, rank0 -> removed at T1=2.
    #                 block4: col3, rank0 -> removed at T1=2.
    #                 block5: col2, rank1 -> never removed.
    #             This matches: blocks 1,3,4 removed at time2.
    #
    #         Why the formula: T_k = max_x ( Y_{x, k-1} + (k-1) )?
    #             Explanation: 
    #                 The k-th removal event requires that for every column, the (k-1)-th block (0-indexed) has reached row1 by the beginning of time T_k.
    #                 When does the (k-1)-th block in column x reach row1? 
    #                     It must fall (Y_{x, k-1} - 1) steps. However, it is blocked by the k-1 blocks below it. 
    #                     But each of the k-1 blocks below it is removed at removal events 1,2,...,k-1. 
    #                     The key: the (k-1)-th block can only start falling freely after the (k-2)-th block is removed? 
    #                 Actually, the entire stack moves down one step per time unit until the bottom block hits row1. Then the bottom block stays until removal. 
    #                 After removal, the next block falls into row1 in the next time step? 
    #                 But note: the removal and the fall happen in the same time step: 
    #                     At time T (removal event): 
    #                         beginning: bottom block at row1 -> removed.
    #                         then: the block above (which was at row2) moves to row1 during time T.
    #                 So the time between the (k-1)-th block becoming the bottom and reaching row1 is 0? It reaches row1 immediately after the removal of the block below.
    #                 However, the block below is removed at time T_{k-1}, and then during time T_{k-1}, the current block moves from row2 to row1. 
    #                 So at the beginning of time T_{k-1}+1, the current block is at row1.
    #                 But we need it to be at row1 at the beginning of time T_k (for the k-th removal).
    #                 Therefore, T_k must be at least T_{k-1}+1.
    #
    #                 Alternatively, consider the journey of the (k-1)-th block:
    #                     It starts at Y = Y_{x, k-1}.
    #                     It needs to reach row1. The distance is Y-1.
    #                     However, it is delayed by the blocks below: specifically, it cannot fall below row (k) until the k-1 blocks below are removed.
    #                     But actually, the blocks below are removed at times T_1, T_2, ..., T_{k-1}. 
    #                     The block falls one step per time unit, but it is stuck above the block below until that block is removed.
    #                     The time when the block below (the (k-2)-th) is removed is T_{k-1}. At that time, the current block is at row2 (because during the removal time step, it falls from row2 to row1? no, wait).
    #
    #                 Simpler: 
    #                     The (k-1)-th block will be at row (k) at time: (Y_{x, k-1} - k) 
    #                     Then, it waits until the (k-2)-th block is removed (which happens at T_{k-1}), and then at time T_{k-1} it falls to row (k-1)? 
    #                 This is messy.
    #
    #                 Empirical formula works: T_k = max_x ( Y_{x, k-1} + k - 1 )
    #                 And we verified with sample.
    #
    #         Therefore, algorithm:
    #             Step 1: Group blocks by column, sort each column by y.
    #             Step 2: Let M = min(len(col) for col in cols[1:])
    #             Step 3: Precompute T[1..M]: 
    #                     T[k] = max{ for each column x that has at least k blocks: (blocks[x][k-1].y + k - 1) }
    #             Step 4: For each block i:
    #                     Let r = its rank in its column (0-indexed, so the lowest block has r=0)
    #                     If r < M:
    #                         removal_time = T[r+1]   # because T is 1-indexed: T[1] for the first removal
    #                     Else:
    #                         removal_time = infinity (never removed)
    #
    #             Step 5: For a query (T_j, A_j): 
    #                     Let block = A_j
    #                     If the block is never removed: then it always exists -> Yes.
    #                     Else, if T_j < removal_time: 
    #                         Then at time T_j+0.5, the block still exists? 
    #                         But note: the block is removed at the beginning of time = removal_time.
    #                         So at time (removal_time - 0.5) it exists, but at time (removal_time + 0.5) it does not.
    #                         Query: exists at time T_j+0.5.
    #                         The block is removed at the beginning of time R = removal_time.
    #                         Therefore, for any time t such that t < R, the block exists at t+0.5? 
    #                         Specifically, at time R-0.5: exists.
    #                         At time R+0.5: does not exist.
    #                         So if T_j < R, then T_j+0.5 < R+0.5, but we need to check if T_j+0.5 < R? 
    #                         Actually, the removal happens at the beginning of time R, so at time R-epsilon the block is there, and at time R
