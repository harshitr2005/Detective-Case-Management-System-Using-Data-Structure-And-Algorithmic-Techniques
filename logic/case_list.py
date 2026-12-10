from datetime import date


class Case:
    def __init__(self, case_id, suspect_name, status="Open", priority="Medium"):
        self.case_id = case_id
        self.suspect_name = suspect_name
        self.status = status
        self.priority = priority
        self.date_opened = date.today().isoformat()
        self.next = None


class CaseList:
    def __init__(self):
        self.head = None

    def insert(self, case_id, suspect_name, status="Open", priority="Medium"):
        new_case = Case(case_id, suspect_name, status, priority)
        if self.head is None:
            self.head = new_case
            return new_case
        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_case
        return new_case

    def delete(self, case_id):
        current = self.head
        previous = None
        while current is not None:
            if current.case_id == case_id:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                return True
            previous = current
            current = current.next
        return False

    def traverse(self):
        cases = []
        current = self.head
        while current is not None:
            cases.append(current)
            current = current.next
        return cases