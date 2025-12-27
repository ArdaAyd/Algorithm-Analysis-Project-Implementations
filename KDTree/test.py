import time
import random
import math
import matplotlib.pyplot as plt
from implementation import KDTree

# --- BENCHMARK UTILS ---

def brute_force_knn(points, target, k):
    distances = []
    for p in points:
        dist = math.sqrt(sum((p[i] - target[i])**2 for i in range(len(p))))
        distances.append((dist, p))
    distances.sort(key=lambda x: x[0])
    return distances[:k]

# --- MAIN EXECUTION ---

if __name__ == "__main__":
    random.seed(42)
    
    # A. CONFIGURATION
    N_POINTS = 50000
    N_VISUAL = 50
    K = 5
    DOMAIN_SIZE = 1000

    print("=== PART 1: PERFORMANCE BENCHMARK ===")
    large_data = [(random.randint(0, DOMAIN_SIZE), random.randint(0, DOMAIN_SIZE)) for _ in range(N_POINTS)]
    target = (500, 500)

    t0 = time.time()
    tree = KDTree(large_data, k=2)
    print(f"Build Time ({N_POINTS} points): {(time.time()-t0)*1000:.2f} ms")

    t0 = time.time()
    for _ in range(100):
        tree.k_nearest_neighbors(target, K)
    kd_time = (time.time()-t0)*1000 / 100
    print(f"K-D Tree Search Time (Avg): {kd_time:.4f} ms")

    t0 = time.time()
    for _ in range(100):
        brute_force_knn(large_data, target, K)
    bf_time = (time.time()-t0)*1000 / 100
    print(f"Brute Force Search Time (Avg): {bf_time:.4f} ms")
    
    print(f"Speedup: {bf_time/kd_time:.2f}x faster")

    print("\n=== PART 2: VISUALIZATION GENERATION ===")
    
    visual_data = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(N_VISUAL)]
    visual_tree = KDTree(visual_data, k=2)
    visual_target = (50, 50)
    
    neighbors = visual_tree.k_nearest_neighbors(visual_target, K)
    
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_title(f"K-D Tree Partitioning (N={N_VISUAL})")
    
    visual_tree.plot_2d(ax, 0, 100, 0, 100)
    
    ax.scatter(visual_target[0], visual_target[1], c='red', marker='x', s=100, label='Target')
    
    for dist, pt in neighbors:
        ax.scatter(pt[0], pt[1], c='green', s=80, edgecolors='black', label='Neighbor' if pt == neighbors[0][1] else "")
        ax.plot([visual_target[0], pt[0]], [visual_target[1], pt[1]], 'r--', alpha=0.3)
        circle = plt.Circle(visual_target, dist, color='red', fill=False, linestyle=':', alpha=0.3)
        ax.add_patch(circle)

    plt.legend(loc='upper right')
    plt.savefig('kdtree_visualization.png')
    plt.show()
