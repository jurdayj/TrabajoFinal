"""
lexer.py
Analizador léxico para el lenguaje Mini-0
"""

import sys
from tokens import Token, TokenType, KEYWORDS


class Lexer:
    """
    Analizador léxico (tokenizador) para Mini-0
    """

    def __init__(self, source_code):
        # (1) Inicializamos el código fuente y los contadores de posición
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.current_char = self.source[0] if self.source else None
        self.tokens = []

    def error(self, message):
        """Reporta un error léxico"""
        print(
            f"Error léxico en línea {self.line}, columna {self.column}: {message}",
            file=sys.stderr,
        )
        sys.exit(1)

    def advance(self):
        """(2) Avanza al siguiente carácter en el código fuente"""
        if self.current_char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        self.pos += 1
        if self.pos < len(self.source):
            self.current_char = self.source[self.pos]
        else:
            self.current_char = None

    def peek(self, offset=1):
        """(3) Observa un carácter adelante sin avanzar"""
        peek_pos = self.pos + offset
        if peek_pos < len(self.source):
            return self.source[peek_pos]
        return None

    def skip_whitespace(self):
        """(4) Salta espacios en blanco que no son saltos de línea"""
        while self.current_char and self.current_char in " \t\r":
            self.advance()

    def skip_line_comment(self):
        """(5) Salta comentarios de línea //"""
        # Asumimos que ya leímos '//'
        while self.current_char and self.current_char != "\n":
            self.advance()

    def skip_block_comment(self):
        """(6) Salta comentarios de bloque /* ... */"""
        # Asumimos que ya leímos '/*'
        while self.current_char:
            if self.current_char == "*" and self.peek() == "/":
                self.advance()  # skip '*'
                self.advance()  # skip '/'
                return
            self.advance()
        self.error("Comentario de bloque sin cerrar")

    def read_string(self):
        """(7) Lee un literal string entre comillas dobles"""
        start_line = self.line
        start_col = self.column
        lexeme = '"'
        self.advance()  # skip opening "

        while self.current_char and self.current_char != '"':
            if self.current_char == "\\":
                lexeme += self.current_char
                self.advance()
                if self.current_char in ["\\", "n", "t", '"']:
                    lexeme += self.current_char
                    self.advance()
                else:
                    self.error(f"Escape inválido: \\{self.current_char}")
            else:
                lexeme += self.current_char
                self.advance()

        if not self.current_char:
            self.error("String sin cerrar")

        lexeme += '"'
        self.advance()  # skip closing "
        return Token(TokenType.LITSTRING, lexeme, start_line, start_col)

    def read_number(self):
        """(8) Lee un número decimal o hexadecimal"""
        start_line = self.line
        start_col = self.column
        lexeme = ""

        # (9) Detectar si es hexadecimal (0x...)
        if self.current_char == "0" and self.peek() in ["x", "X"]:
            lexeme += self.current_char
            self.advance()
            lexeme += self.current_char
            self.advance()

            # (10) Leer dígitos hexadecimales
            if not (
                self.current_char and self.current_char in "0123456789abcdefABCDEF"
            ):
                self.error("Hexadecimal inválido")

            while self.current_char and self.current_char in "0123456789abcdefABCDEF":
                lexeme += self.current_char
                self.advance()
        else:
            # (11) Número decimal
            while self.current_char and self.current_char.isdigit():
                lexeme += self.current_char
                self.advance()

        return Token(TokenType.LITNUMERAL, lexeme, start_line, start_col)

    def read_identifier(self):
        """(12) Lee un identificador o palabra reservada"""
        start_line = self.line
        start_col = self.column
        lexeme = ""

        # (13) Letra o underscore seguido de letras, dígitos o underscores
        while self.current_char and (
            self.current_char.isalnum() or self.current_char == "_"
        ):
            lexeme += self.current_char
            self.advance()

        # (14) Verificar si es palabra reservada
        token_type = KEYWORDS.get(lexeme, TokenType.ID)
        return Token(token_type, lexeme, start_line, start_col)

    def get_next_token(self):
        """(15) Obtiene el siguiente token del código fuente"""

        while self.current_char:
            # (16) Saltar espacios en blanco (excepto saltos de línea)
            if self.current_char in " \t\r":
                self.skip_whitespace()
                continue

            # (17) Detectar saltos de línea (NL)
            if self.current_char == "\n":
                line = self.line
                col = self.column
                self.advance()
                # Consumir múltiples NL consecutivos como un solo NL
                while self.current_char == "\n":
                    self.advance()
                return Token(TokenType.NL, "\\n", line, col)

            # (18) Comentarios
            if self.current_char == "/":
                if self.peek() == "/":
                    self.advance()
                    self.advance()
                    self.skip_line_comment()
                    continue
                elif self.peek() == "*":
                    self.advance()
                    self.advance()
                    self.skip_block_comment()
                    continue
                else:
                    # (19) Operador división
                    line = self.line
                    col = self.column
                    self.advance()
                    return Token(TokenType.DIV, "/", line, col)

            # (20) Strings
            if self.current_char == '"':
                return self.read_string()

            # (21) Números
            if self.current_char.isdigit():
                return self.read_number()

            # (22) Identificadores y palabras reservadas
            if self.current_char.isalpha() or self.current_char == "_":
                return self.read_identifier()

            # (23) Operadores de dos caracteres
            line = self.line
            col = self.column

            if self.current_char == ">" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(TokenType.GE, ">=", line, col)

            if self.current_char == "<" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(TokenType.LE, "<=", line, col)

            if self.current_char == "<" and self.peek() == ">":
                self.advance()
                self.advance()
                return Token(TokenType.NE, "<>", line, col)

            # (24) Operadores y signos de un carácter
            single_char_tokens = {
                "+": TokenType.PLUS,
                "-": TokenType.MINUS,
                "*": TokenType.MULT,
                ">": TokenType.GT,
                "<": TokenType.LT,
                "=": TokenType.EQ,
                "(": TokenType.LPAREN,
                ")": TokenType.RPAREN,
                "[": TokenType.LBRACKET,
                "]": TokenType.RBRACKET,
                ",": TokenType.COMMA,
                ":": TokenType.COLON,
            }

            if self.current_char in single_char_tokens:
                token_type = single_char_tokens[self.current_char]
                lexeme = self.current_char
                self.advance()
                return Token(token_type, lexeme, line, col)

            # (25) Carácter no reconocido
            self.error(f"Carácter no reconocido: '{self.current_char}'")

        # (26) Fin de archivo
        return Token(TokenType.EOF, "", self.line, self.column)

    def tokenize(self):
        """(27) Genera todos los tokens del código fuente"""
        self.tokens = []
        while True:
            token = self.get_next_token()
            self.tokens.append(token)
            if token.type == TokenType.EOF:
                break
        return self.tokens
