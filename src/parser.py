import re
from .expressions import Variable, Lambda, Application, Expression

class Parser:
    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.pos = 0

    def current_token(self) -> str | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        self.pos += 1

    def parse(self) -> Expression:
        return self._parse_expression()

    def _parse_expression(self) -> Expression:
        expr = self._parse_atom()
        while self.current_token() not in [None, ")"]:
            expr = Application(expr, self._parse_atom())
        return expr

    def _parse_atom(self) -> Expression:
        token = self.current_token()
        if token == "(":
            self.advance()
            expr = self._parse_expression()
            if self.current_token() == ")":
                self.advance()
                return expr
            else:
                raise Exception("Mismatched parentheses")
        elif token in ["λ", "\\"]:
            self.advance()
            var = self.current_token()
            self.advance()
            if self.current_token() != ".":
                raise Exception("Expected '.' after lambda variable")
            self.advance()
            body = self._parse_expression()
            return Lambda(var, body)
        else:
            self.advance()
            return Variable(token)

def parse_code(code: str) -> Expression:
    tokens = re.findall(r"[\\λ.]|[()]|[^\\λ.()\s]+", code)
    parser = Parser(tokens)
    return parser.parse()
