class Queue:
    def __init__(self):
        self.items = []

    def enqueue(self, case):
        self.items.append(case)

    def dequeue(self):
        if len(self.items) == 0:
            return None
        return self.items.pop(0)

    def is_empty(self):
        return len(self.items) == 0