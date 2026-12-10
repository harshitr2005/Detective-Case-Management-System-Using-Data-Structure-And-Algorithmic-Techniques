def evaluate_expression(expression):
    tokens = expression.split()
    values = []
    operators = []

    def apply_operator():
        op = operators.pop()
        b = values.pop()
        a = values.pop()
        if op == "+":
            values.append(a + b)
        elif op == "-":
            values.append(a - b)
        elif op == "*":
            values.append(a * b)
        elif op == "/":
            values.append(a / b)

    precedence = {"+": 1, "-": 1, "*": 2, "/": 2}

    for token in tokens:
        if token.replace(".", "", 1).isdigit():
            values.append(float(token))
        elif token in precedence:
            while (operators and operators[-1] in precedence and
                   precedence[operators[-1]] >= precedence[token]):
                apply_operator()
            operators.append(token)

    while operators:
        apply_operator()

    return values[0] if values else None