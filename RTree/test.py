import matplotlib.pyplot as plt
import matplotlib.patches as patches
import random
import time
from implementation import RTree, Rect, Item

# --- VISUALIZATION ---

def visualize_rtree(rtree, query_box=None, title="R-Tree Visualization"):
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_title(title)

    def draw_node(node, level):
        if not node.mbr: return
        
        color = 'blue' if node.is_leaf else 'gray'
        linestyle = '-' if node.is_leaf else '--'
        width = node.mbr.x2 - node.mbr.x1
        height = node.mbr.y2 - node.mbr.y1
        
        rect_patch = patches.Rectangle((node.mbr.x1, node.mbr.y1), width, height, 
                                     linewidth=1, edgecolor=color, facecolor='none', linestyle=linestyle)
        ax.add_patch(rect_patch)

        if node.is_leaf:
            for item in node.items:
                w = item.rect.x2 - item.rect.x1
                h = item.rect.y2 - item.rect.y1
                item_patch = patches.Rectangle((item.rect.x1, item.rect.y1), w, h,
                                             linewidth=1, edgecolor='green', facecolor='lightgreen', alpha=0.5)
                ax.add_patch(item_patch)
        else:
            for child in node.items:
                draw_node(child, level + 1)

    draw_node(rtree.root, 0)

    if query_box:
        qw = query_box.x2 - query_box.x1
        qh = query_box.y2 - query_box.y1
        q_patch = patches.Rectangle((query_box.x1, query_box.y1), qw, qh,
                                  linewidth=2, edgecolor='red', facecolor='red', alpha=0.2, label='Query Box')
        ax.add_patch(q_patch)
        ax.legend()

    plt.savefig('rtree_visualization.png')
    plt.show()

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    rtree = RTree(max_children=4)
    items = []
    print("Building R-Tree...")
    
    for _ in range(50):
        x = random.randint(0, 90)
        y = random.randint(0, 90)
        w = random.randint(2, 8)
        h = random.randint(2, 8)
        rect = Rect(x, y, x + w, y + h)
        item = Item(rect)
        rtree.insert(item)
        items.append(item)

    query_box = Rect(40, 40, 60, 60)
    print(f"Query Box: ({query_box.x1}, {query_box.y1}) - ({query_box.x2}, {query_box.y2})")
    
    start_time = time.time()
    results = rtree.search(query_box)
    duration = (time.time() - start_time) * 1000
    
    print(f"Items Found: {len(results)}")
    print(f"Query Time: {duration:.4f} ms")

    print("Generating visualization...")
    visualize_rtree(rtree, query_box)
