"""Paging and segmentation address translator."""
PAGE_SIZE = 1024
PAGE_TABLE = {0: 5, 1: 2, 2: 9, 3: 1}
SEGMENT_TABLE = {0: (1000, 400), 1: (2200, 300), 2: (500, 150)}

def translate_page(logical_address):
    page = logical_address // PAGE_SIZE
    offset = logical_address % PAGE_SIZE
    if page not in PAGE_TABLE:
        return f"PAGE FAULT: page {page} is not present in the page table."
    frame = PAGE_TABLE[page]
    return frame * PAGE_SIZE + offset

def translate_segment(segment, offset):
    if segment not in SEGMENT_TABLE:
        return f"SEGMENTATION FAULT: segment {segment} does not exist."
    base, limit = SEGMENT_TABLE[segment]
    if offset >= limit:
        return f"SEGMENTATION FAULT: offset {offset} >= limit {limit}."
    return base + offset

if __name__ == "__main__":
    print("Paging translations:")
    for address in [260, 1500, 3000, 5000]:
        print(f"  {address} -> {translate_page(address)}")

    print("\nSegmentation translations:")
    for pair in [(0, 150), (1, 350), (2, 100)]:
        print(f"  {pair} -> {translate_segment(*pair)}")
