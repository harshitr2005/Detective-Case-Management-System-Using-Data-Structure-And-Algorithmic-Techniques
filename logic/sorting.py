def merge_sort(items, key):
    counter = [0]

    def sort(lst):
        if len(lst) <= 1:
            return lst
        mid = len(lst) // 2
        left = sort(lst[:mid])
        right = sort(lst[mid:])
        merged = []
        i = 0
        j = 0
        while i < len(left) and j < len(right):
            counter[0] += 1
            if key(left[i]) <= key(right[j]):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        return merged

    return sort(list(items)), counter[0]


def insertion_sort(items, key):
    arr = list(items)
    comparisons = 0
    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if key(arr[j]) > key(current):
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = current
    return arr, comparisons