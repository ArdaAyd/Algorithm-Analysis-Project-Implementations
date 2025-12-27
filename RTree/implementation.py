# --- R-TREE IMPLEMENTATION ---

class Rect:
    def __init__(self, x1, y1, x2, y2):
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2

    def area(self):
        return (self.x2 - self.x1) * (self.y2 - self.y1)

    def intersects(self, other):
        return not (self.x2 < other.x1 or self.x1 > other.x2 or
                    self.y2 < other.y1 or self.y1 > other.y2)

    def union(self, other):
        return Rect(min(self.x1, other.x1), min(self.y1, other.y1),
                    max(self.x2, other.x2), max(self.y2, other.y2))

class Item:
    def __init__(self, rect, data=None):
        self.rect = rect
        self.data = data

class Node:
    def __init__(self, is_leaf=True):
        self.is_leaf = is_leaf
        self.items = []     # Items if leaf, Child Nodes if not
        self.mbr = None     # Minimum Bounding Rectangle

    def update_mbr(self):
        if not self.items:
            return
        
        if self.is_leaf:
            new_mbr = self.items[0].rect
            for item in self.items[1:]:
                new_mbr = new_mbr.union(item.rect)
        else:
            new_mbr = self.items[0].mbr
            for child in self.items[1:]:
                new_mbr = new_mbr.union(child.mbr)
        self.mbr = new_mbr

class RTree:
    def __init__(self, max_children=4):
        self.root = Node(is_leaf=True)
        self.max_children = max_children

    def insert(self, item):
        self._insert_recursive(self.root, item)
        if len(self.root.items) > self.max_children:
            new_root = Node(is_leaf=False)
            new_root.items = self._split_node(self.root)
            new_root.update_mbr()
            self.root = new_root

    def _insert_recursive(self, node, item):
        if node.is_leaf:
            node.items.append(item)
        else:
            best_child = min(node.items, key=lambda child: child.mbr.union(item.rect).area() - child.mbr.area())
            self._insert_recursive(best_child, item)
            
            if len(best_child.items) > self.max_children:
                new_children = self._split_node(best_child)
                node.items.remove(best_child)
                node.items.extend(new_children)
        
        node.update_mbr()

    def _split_node(self, node):
        if node.is_leaf:
            node.items.sort(key=lambda item: item.rect.x1)
            mid = len(node.items) // 2
            
            node1 = Node(is_leaf=True)
            node1.items = node.items[:mid]
            node1.update_mbr()
            
            node2 = Node(is_leaf=True)
            node2.items = node.items[mid:]
            node2.update_mbr()
            return [node1, node2]
        else:
            node.items.sort(key=lambda child: child.mbr.x1)
            mid = len(node.items) // 2
            
            node1 = Node(is_leaf=False)
            node1.items = node.items[:mid]
            node1.update_mbr()
            
            node2 = Node(is_leaf=False)
            node2.items = node.items[mid:]
            node2.update_mbr()
            return [node1, node2]

    def search(self, query_box):
        return self._search_recursive(self.root, query_box)

    def _search_recursive(self, node, query_box):
        results = []
        if not node.mbr or not node.mbr.intersects(query_box):
            return results

        if node.is_leaf:
            for item in node.items:
                if item.rect.intersects(query_box):
                    results.append(item)
        else:
            for child in node.items:
                results.extend(self._search_recursive(child, query_box))
        return results
