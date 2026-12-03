import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    N = int(next(iterator))
    
    dice = []
    for _ in range(N):
        K = int(next(iterator))
        faces = []
        for _ in range(K):
            faces.append(int(next(iterator)))
        dice.append(faces)
    
    # Precompute frequency maps for each die to speed up intersection calculation
    # However, since sum of K_i <= 10^5 and N <= 100, a direct O(N^2 * average_K) might be too slow if not careful.
    # But note: calculating the probability between die i and die j involves iterating over the smaller set or using a hash map.
    # The probability is (1/K_i) * (1/K_j) * (number of matching pairs).
    # Number of matching pairs = sum_{v} (count_i[v] * count_j[v])
    
    # Let's precompute frequency dictionaries for all dice.
    freq_maps = []
    for faces in dice:
        from collections import Counter
        freq_maps.append(Counter(faces))
    
    max_prob = 0.0
    
    # Iterate over all pairs (i, j) with i < j
    for i in range(N):
        for j in range(i + 1, N):
            map_i = freq_maps[i]
            map_j = freq_maps[j]
            
            # To optimize, iterate over the smaller dictionary
            if len(map_i) > len(map_j):
                map_i, map_j = map_j, map_i
            
            match_count = 0
            for val, count_i in map_i.items():
                if val in map_j:
                    match_count += count_i * map_j[val]
            
            prob = match_count / (len(dice[i]) * len(dice[j]))
            if prob > max_prob:
                max_prob = prob
                
    print(f"{max_prob:.15f}")

if __name__ == '__main__':
    solve()
