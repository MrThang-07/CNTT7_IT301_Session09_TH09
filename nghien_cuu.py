"""Nghiên cứu __slots__: so sánh bộ nhớ node thường và node có __slots__. Chạy: python nghien_cuu.py"""
import sys
import tracemalloc

N = 100000


class Node:
    """Node thường: thuộc tính lưu trong __dict__ của từng đối tượng."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class SlotNode:
    """Node có __slots__: cùng thuộc tính value, next nhưng không có __dict__."""
    __slots__ = ("value", "next")

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def peak_memory(node_class):
    """Bộ nhớ đỉnh (byte) của tracemalloc khi tạo N node và giữ trong list."""
    tracemalloc.start()
    nodes = [node_class(k) for k in range(N)]
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del nodes
    return peak


plain, slotted = Node(1), SlotNode(1)
plain_size = sys.getsizeof(plain) + sys.getsizeof(plain.__dict__)   # node thường cộng cả __dict__
print(f"Node thường: getsizeof(node) + getsizeof(__dict__) = {plain_size} byte")
print(f"Node __slots__: getsizeof(node) = {sys.getsizeof(slotted)} byte")
peak_plain = peak_memory(Node)
peak_slots = peak_memory(SlotNode)
print(f"tracemalloc đỉnh khi tạo {N} node thường: {peak_plain} byte")
print(f"tracemalloc đỉnh khi tạo {N} node __slots__: {peak_slots} byte")
print(f"Tỉ lệ node thường / node __slots__: {peak_plain / peak_slots:.2f}")
