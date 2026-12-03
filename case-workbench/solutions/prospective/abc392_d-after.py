import sys
from collections import Counter

def solve():
    input = sys.stdin.read
    data = input().split()
    
    iterator = iter(data)
    try:
        N = int(next(iterator))
    except StopIteration:
        return
    
    dice_lengths = []
    freq_maps = []
    
    for _ in range(N):
        K = int(next(iterator))
        dice_lengths.append(K)
        faces = []
        for _ in range(K):
            faces.append(int(next(iterator)))
        freq_maps.append(Counter(faces))
    
    max_prob = 0.0
    
    for i in range(N):
        for j in range(i + 1, N):
            map_i = freq_maps[i]
            map_j = freq_maps[j]
            
            # Iterate over the smaller dictionary for efficiency
            if len(map_i) > len(map_j):
                map_i, map_j = map_j, map_i
            
            match_count = 0
            for val, count_i in map_i.items():
                if val in map_j:
                    match_count += count_i * map_j[val]
            
            prob = match_count / (dice_lengths[i] * dice_lengths[j])
            if prob > max_prob:
                max_prob = prob
                
    print(f"{max_prob:.15f}")

if __name__ == '__main__':
    solve()
