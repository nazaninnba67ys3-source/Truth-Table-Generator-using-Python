
import itertools
import re


# Tokenize the logical expression
def tokenize(expression):
    pattern = r'<->|->|[!&|^()]|[A-Za-z][A-Za-z0-9_]*'
    tokens = re.findall(pattern, expression)

    if ''.join(tokens).replace(' ', '') != re.sub(r'\s+', '', expression):
        raise ValueError("Invalid character in expression!")

    return tokens


# Parser for logical expressions
class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, token=None):
        current = self.current()

        if current is None:
            raise ValueError("Unexpected end of expression!")

        if token is not None and current != token:
            raise ValueError(f"Expected {token}, got {current}")

        self.pos += 1
        return current

    # Biconditional
    def parse_iff(self):
        node = self.parse_implication()

        while self.current() == '<->':
            self.eat('<->')
            right = self.parse_implication()
            node = ('iff', node, right)

        return node

    # Implication (right associative)
    def parse_implication(self):
        left = self.parse_or()

        if self.current() == '->':
            self.eat('->')
            right = self.parse_implication()
            return ('implies', left, right)

        return left

    # OR
    def parse_or(self):
        node = self.parse_xor()

        while self.current() == '|':
            self.eat('|')
            node = ('or', node, self.parse_xor())

        return node

    # XOR
    def parse_xor(self):
        node = self.parse_and()

        while self.current() == '^':
            self.eat('^')
            node = ('xor', node, self.parse_and())

        return node

    # AND
    def parse_and(self):
        node = self.parse_not()

        while self.current() == '&':
            self.eat('&')
            node = ('and', node, self.parse_not())

        return node

    # NOT
    def parse_not(self):
        if self.current() == '!':
            self.eat('!')
            return ('not', self.parse_not())

        return self.parse_primary()

    # Variables and parentheses
    def parse_primary(self):
        token = self.current()

        if token == '(':
            self.eat('(')
            node = self.parse_iff()
            self.eat(')')
            return node

        if token is None:
            raise ValueError("Incomplete expression!")

        if re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', token):
            self.eat()
            return ('var', token)

        raise ValueError(f"Unexpected token: {token}")


# Evaluate the expression
def evaluate(node, values):

    operation = node[0]

    if operation == 'var':
        return values[node[1]]

    if operation == 'not':
        return not evaluate(node[1], values)

    left = evaluate(node[1], values)
    right = evaluate(node[2], values)

    if operation == 'and':
        return left and right

    if operation == 'or':
        return left or right

    if operation == 'xor':
        return left != right

    if operation == 'implies':
        return (not left) or right

    if operation == 'iff':
        return left == right


# Generate truth table
def truth_table(expression):

    tokens = tokenize(expression)

    parser = Parser(tokens)
    tree = parser.parse_iff()

    if parser.current() is not None:
        raise ValueError("Invalid expression!")

    variables = sorted({
        token for token in tokens
        if re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', token)
    })

    if not variables:
        raise ValueError("No simple propositions found!")

    combinations = itertools.product(
        [True, False],
        repeat=len(variables)
    )

    # Print table header
    print("\nTRUTH TABLE")
    print("-" * (12 * (len(variables) + 1)))

    header = variables + ["Result"]
    print(" | ".join(header))

    print("-" * (12 * (len(variables) + 1)))

    # Print all truth values
    count = 0

    for combination in combinations:

        values = dict(zip(variables, combination))

        result = evaluate(tree, values)

        row = [
            "T" if values[v] else "F"
            for v in variables
        ]

        row.append("T" if result else "F")

        print(" | ".join(row))
        count += 1

    print("-" * (12 * (len(variables) + 1)))

    print("Number of simple propositions:", len(variables))
    print("Number of truth table rows:", count)


# Main program
def main():

    print("================================")
    print(" COMPOUND PROPOSITION EVALUATOR")
    print("================================")

    print("\nLogical operators:")
    print("!   : NOT")
    print("&   : AND")
    print("|   : OR")
    print("^   : XOR")
    print("->  : IMPLIES")
    print("<-> : BICONDITIONAL")

    expression = input("\nEnter your proposition: ")

    try:
        truth_table(expression)

    except ValueError as error:
        print("\nError:", error)


if __name__ == "__main__":
    main()
