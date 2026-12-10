def best_evidence(clues, budget, return_table=False):
    # 0/1 knapsack: each clue is used once or not at all
    n = len(clues)

    # table[i][w] = best total strength using only the first i clues within w hours
    table = []
    for i in range(n + 1):
        table.append([0] * (budget + 1))

    for i in range(1, n + 1):
        hours = clues[i - 1]["hours"]
        strength = clues[i - 1]["strength"]
        for w in range(budget + 1):
            table[i][w] = table[i - 1][w]  # skip this clue
            if hours <= w:
                take_it = table[i - 1][w - hours] + strength
                if take_it > table[i][w]:
                    table[i][w] = take_it  # taking it is better

    # walk backwards through the table to find which clues were chosen
    chosen = []
    w = budget
    for i in range(n, 0, -1):
        if table[i][w] != table[i - 1][w]:
            chosen.append(clues[i - 1])
            w -= clues[i - 1]["hours"]
    chosen.reverse()

    if return_table:
        return chosen, table[n][budget], table
    return chosen, table[n][budget]
