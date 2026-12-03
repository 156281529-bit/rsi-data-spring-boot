import sys
import math

def solve():
    input = sys.stdin.read
    data = input().split()
    
    if not data:
        return
    
    n = int(data[0])
    points = []
    idx = 1
    for _ in range(n):
        x = int(data[idx])
        y = int(data[idx+1])
        points.append((x, y))
        idx += 2
    
    total_cost = 0.0
    curr_x, curr_y = 0, 0
    
    for x, y in points:
        dist = math.hypot(curr_x - x, curr_y - y)
        total_cost += dist
        curr_x, curr_y = x, y
    
    # Return to origin
    dist = math.hypot(curr_x, curr_y)
    total_cost += dist
    
    print(total_cost)

if __name__ == '__main__':
    solve()
