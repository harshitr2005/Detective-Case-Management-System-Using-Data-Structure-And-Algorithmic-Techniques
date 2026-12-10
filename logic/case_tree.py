class TreeNode:
    def __init__(self, case_id, suspect_name):
        self.case_id = case_id
        self.suspect_name = suspect_name
        self.left = None
        self.right = None


class CaseTree:
    def __init__(self):
        self.root = None

    def insert_root(self, case_id, suspect_name):
        self.root = TreeNode(case_id, suspect_name)

    def add_child(self, parent_id, case_id, suspect_name, side):
        parent_node = self._find(self.root, parent_id)
        if parent_node is None:
            return False
        new_node = TreeNode(case_id, suspect_name)
        if side == "left":
            parent_node.left = new_node
        else:
            parent_node.right = new_node
        return True

    def _find(self, node, case_id):
        if node is None:
            return None
        if node.case_id == case_id:
            return node
        found_left = self._find(node.left, case_id)
        if found_left is not None:
            return found_left
        return self._find(node.right, case_id)

    def inorder(self):
        result = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node, result):
        if node is not None:
            self._inorder_recursive(node.left, result)
            result.append(node.case_id)
            self._inorder_recursive(node.right, result)

    def preorder(self):
        result = []
        self._preorder_recursive(self.root, result)
        return result

    def _preorder_recursive(self, node, result):
        if node is not None:
            result.append(node.case_id)
            self._preorder_recursive(node.left, result)
            self._preorder_recursive(node.right, result)

    def postorder(self):
        result = []
        self._postorder_recursive(self.root, result)
        return result

    def _postorder_recursive(self, node, result):
        if node is not None:
            self._postorder_recursive(node.left, result)
            self._postorder_recursive(node.right, result)
            result.append(node.case_id)

    def to_graph(self):
        nodes = []
        edges = []
        if self.root is None:
            return {"nodes": nodes, "edges": edges}

        def traverse(node):
            if node is None:
                return
            nodes.append({
                "id": node.case_id,
                "label": f"#{node.case_id} {node.suspect_name}"
            })
            if node.left:
                edges.append({"from": node.case_id, "to": node.left.case_id, "label": "Left lead"})
                traverse(node.left)
            if node.right:
                edges.append({"from": node.case_id, "to": node.right.case_id, "label": "Right lead"})
                traverse(node.right)

        traverse(self.root)
        return {"nodes": nodes, "edges": edges}
