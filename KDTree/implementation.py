import math
import heapq

# --- KD-TREE IMPLEMENTATION ---

class Node:
    def __init__(self, point, left=None, right=None, axis=0):
        self.point = point
        self.left = left
        self.right = right
        self.axis = axis

class KDTree:
    def __init__(self, points, k=2):
        self.k = k
        self.root = self.build_tree(points, depth=0)
        self.best_heap = []

    def build_tree(self, points, depth):
        if not points:
            return None
        
        axis = depth % self.k
        points.sort(key=lambda x: x[axis])
        median_idx = len(points) // 2
        
        return Node(
            point=points[median_idx],
            left=self.build_tree(points[:median_idx], depth + 1),
            right=self.build_tree(points[median_idx + 1:], depth + 1),
            axis=axis
        )

    def distance_squared(self, p1, p2):
        return sum((p1[i] - p2[i]) ** 2 for i in range(self.k))

    def k_nearest_neighbors(self, target, k_neighbors):
        self.best_heap = []
        self._search(self.root, target, k_neighbors)
        
        results = []
        while self.best_heap:
            dist_sq, point = heapq.heappop(self.best_heap)
            results.append((math.sqrt(-dist_sq), point))
        return results[::-1]

    def _search(self, node, target, k_neighbors):
        if node is None:
            return

        d_sq = self.distance_squared(node.point, target)
        
        if len(self.best_heap) < k_neighbors:
            heapq.heappush(self.best_heap, (-d_sq, node.point))
        else:
            if d_sq < -self.best_heap[0][0]:
                heapq.heappop(self.best_heap)
                heapq.heappush(self.best_heap, (-d_sq, node.point))
        
        axis = node.axis
        diff = target[axis] - node.point[axis]
        
        near_node = node.left if diff < 0 else node.right
        far_node = node.right if diff < 0 else node.left

        self._search(near_node, target, k_neighbors)

        current_worst_dist = -self.best_heap[0][0] if self.best_heap else float('inf')
        if len(self.best_heap) < k_neighbors or (diff ** 2) < current_worst_dist:
            self._search(far_node, target, k_neighbors)

    def plot_2d(self, ax, min_x, max_x, min_y, max_y):
        """Helper to recursively draw splitting lines"""
        self._plot_recursive(self.root, ax, min_x, max_x, min_y, max_y)

    def _plot_recursive(self, node, ax, min_x, max_x, min_y, max_y):
        if node is None:
            return

        ax.scatter(node.point[0], node.point[1], c='blue', s=10, alpha=0.6)

        if node.axis == 0: # Vertical split (X-axis)
            ax.plot([node.point[0], node.point[0]], [min_y, max_y], 'k-', lw=0.5, alpha=0.5)
            self._plot_recursive(node.left, ax, min_x, node.point[0], min_y, max_y)
            self._plot_recursive(node.right, ax, node.point[0], max_x, min_y, max_y)
        else: # Horizontal split (Y-axis)
            ax.plot([min_x, max_x], [node.point[1], node.point[1]], 'k-', lw=0.5, alpha=0.5)
            self._plot_recursive(node.left, ax, min_x, max_x, min_y, node.point[1])
            self._plot_recursive(node.right, ax, min_x, max_x, node.point[1], max_y)
