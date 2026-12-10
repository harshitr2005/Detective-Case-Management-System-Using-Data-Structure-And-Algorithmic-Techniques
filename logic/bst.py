class BSTNode:
    def __init__(self, case_id, case_data):
        self.case_id = case_id
        self.case_data = case_data
        self.left = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, case_id, case_data):
        if self.root is None:
            self.root = BSTNode(case_id, case_data)
        else:
            self._insert_recursive(self.root, case_id, case_data)

    def _insert_recursive(self, node, case_id, case_data):
        if case_id < node.case_id:
            if node.left is None:
                node.left = BSTNode(case_id, case_data)
            else:
                self._insert_recursive(node.left, case_id, case_data)
        else:
            if node.right is None:
                node.right = BSTNode(case_id, case_data)
            else:
                self._insert_recursive(node.right, case_id, case_data)

    def search(self, case_id):
        return self._search_recursive(self.root, case_id)

    def _search_recursive(self, node, case_id):
        if node is None:
            return None
        if case_id == node.case_id:
            return node.case_data
        elif case_id < node.case_id:
            return self._search_recursive(node.left, case_id)
        else:
            return self._search_recursive(node.right, case_id)