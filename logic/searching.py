def linear_search(items, query):
    q = query.lower()
    matches = []
    comparisons = 0
    for item in items:
        comparisons += 1
        if item["suspect_name"].lower().startswith(q):
            matches.append(item)
    return matches, comparisons


def binary_search(sorted_items, query):
    # sorted_items must already be sorted by lowercase suspect name
    q = query.lower()
    low = 0
    high = len(sorted_items)
    comparisons = 0

    # find the first name that is >= the query
    while low < high:
        mid = (low + high) // 2
        comparisons += 1
        if sorted_items[mid]["suspect_name"].lower() < q:
            low = mid + 1
        else:
            high = mid

    # every name that starts with the query sits right next to each other
    matches = []
    i = low
    while i < len(sorted_items) and sorted_items[i]["suspect_name"].lower().startswith(q):
        matches.append(sorted_items[i])
        i += 1
    return matches, comparisons