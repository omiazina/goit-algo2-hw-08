import random
import time

# -----------------------------
# LRU Cache 
# -----------------------------
class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None

class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node):
        if node != self.head:
            self.remove(node)
            node.next = self.head
            if self.head:
                self.head.prev = node
            self.head = node

    def remove_last(self):
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]
            new_node = self.list.push(key, value)
            self.cache[key] = new_node


# -----------------------------
# Запити
# -----------------------------

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries


# -----------------------------
# Функції без кешу
# -----------------------------

def range_sum_no_cache(array, left, right):
    return sum(array[left:right+1])

def update_no_cache(array, index, value):
    array[index] = value


# -----------------------------
# Функції з кешем
# -----------------------------
cache = LRUCache(1000)

def range_sum_with_cache(array, left, right):
    key = (left, right)
    cached = cache.get(key)
    if cached != -1:
        return cached

    s = sum(array[left:right+1])
    cache.put(key, s)
    return s

def update_with_cache(array, index, value):
    array[index] = value

    # інвалідація: видалити всі cache-keys, у яких діапазон включає index
    keys_to_delete = [k for k in cache.cache if k[0] <= index <= k[1]]
    for k in keys_to_delete:
        node = cache.cache[k]
        cache.list.remove(node)
        del cache.cache[k]


# -----------------------------
# Основна тестова програма
# -----------------------------
if __name__ == "__main__":
    n = 100_000
    q = 50_000

    array1 = [random.randint(1, 10) for _ in range(n)]
    array2 = array1.copy()

    queries = make_queries(n, q)

    # ---- Без кешу ----
    start = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(array1, query[1], query[2])
        else:
            update_no_cache(array1, query[1], query[2])
    no_cache_time = time.time() - start

    # ---- З кешем ----
    start = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(array2, query[1], query[2])
        else:
            update_with_cache(array2, query[1], query[2])
    cache_time = time.time() - start

    # ---- Вивід результатів ----
    print(f"Без кешу : {no_cache_time:8.2f} c")
    print(f"LRU-кеш  : {cache_time:8.2f} c  (прискорення ×{no_cache_time/cache_time:.2f})")
