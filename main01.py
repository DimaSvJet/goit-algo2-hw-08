import random
import time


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


def range_sum_no_cache(array, left, right):  # повертає суму без кешування.
    return sum(array[left:right+1])


def update_no_cache(array, index, value):  # оновлює елемент без кешування.
    array[index] = value
    return array

# виконує пошук у готовому класі LRUCache (ємність K = 1000).
# Якщо cache.get() повертає −1 (cache-miss), обчислює суму, зберігає її методом put() і повертає результат.


def range_sum_with_cache(array, left, right):
    value = cached.get(key=(left, right))
    if value == -1:
        sum_value = range_sum_no_cache(array, left, right)
        cached.put(key=(left, right), value=sum_value)
        return sum_value
    return value

# Оновлює масив і видаляє всі діапазони з кешу, що містять змінений index.
# Інвалідація здійснюється лінійним проходом по ключах кешу


def update_with_cache(array, index, value):
    array[index] = value
    for (L, R), node in list(cached.cache.items()):
        if L <= index <= R:
            cached.list.remove(node)
            del cached.cache[(L, R)]


# n — розмір масиву, для цього завдання використовуйте n = 100_000.
# q — кількість запитів у тесті, для цього завдання використовуйте q = 50_000.
# hot_pool — кількість «гарячих»(часто використовуваних) діапазонів, тобто тих відрізків, до яких запити будуть надходити найчастіше. За замовчуванням 30.
# p_hot — ймовірність, що новий запит типу Range буде взято саме з цього «гарячого» пулу. У нашій моделі це 95  % , тобто практично всі Range-запити дублюють популярні діапазони.
# p_update — частка запитів, які є оновленням значення елемента. У нашому прикладі 3   % (решта 97   % — це запити на суму).


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:        # ~3% запитів — Update
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:                                 # ~97% — Range
            if random.random() < p_hot:       # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:                             # 5% — випадкові діапазони
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

# Виміряйте час виконання всієї послідовності запитів двічі — без кешу
# та з кешем — і виведіть результати у зрозумілому текстовому вигляді, наприклад


if __name__ == "__main__":
    n, q = 100000, 50000
    array0 = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n=n, q=q)
    arr_no_cache = array0.copy()
    arr_with_cache = array0.copy()

    t0 = time.perf_counter()
    for type, a, b in queries:
        if type == "Range":
            range_sum_no_cache(arr_no_cache, a, b)
        else:
            update_no_cache(arr_no_cache, a, b)
    t1 = time.perf_counter()
    no_cache_sec = t1 - t0

    cached = LRUCache(capacity=1000)

    t2 = time.perf_counter()
    for type, a, b in queries:
        if type == "Range":
            range_sum_with_cache(arr_with_cache, a, b)
        else:
            update_with_cache(arr_with_cache, a, b)
    t3 = time.perf_counter()
    with_cache_sec = t3 - t2

    speedup = no_cache_sec / with_cache_sec if with_cache_sec > 0 else 0

    print(f"With out cache: {no_cache_sec:8.2f}s")
    print(
        f"With LRU-cache: {with_cache_sec:8.2f}s, with speed up {speedup:.1f}")
