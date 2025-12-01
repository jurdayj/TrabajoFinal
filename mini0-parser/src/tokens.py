"""
tokens.py
Define los tipos de tokens para el lenguaje Mini-0
"""

from enum import Enum, auto

class TokenType(Enum):
    # Palabras reservadas
    IF = auto()
    ELSE = auto()
    END = auto()
    WHILE = auto()
    LOOP = auto()
    FUN = auto()
    RETURN = auto()
    NEW = auto()
    STRING = auto()
    INT = auto()
    CHAR = auto()
    BOOL = auto()
    TRUE = auto()
    FALSE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    
    # Identificadores y literales
    ID = auto()
    LITNUMERAL = auto()
    LITSTRING = auto()
    
    # Operadores
    PLUS = auto()          # +
    MINUS = auto()         # -
    MULT = auto()          # *
    DIV = auto()           # /
    GT = auto()            # >
    LT = auto()            # <
    GE = auto()            # >=
    LE = auto()            # <=
    EQ = auto()            # =
    NE = auto()            # <>
    
    # Signos de puntuación
    LPAREN = auto()        # (
    RPAREN = auto()        # )
    LBRACKET = auto()      # [
    RBRACKET = auto()      # ]
    COMMA = auto()         # ,
    COLON = auto()         # :
    ASSIGN = auto()        # = (ya cubierto por EQ, pero se usa contextualmente)
    
    # Especiales
    NL = auto()            # Salto de línea relevante
    EOF = auto()           # Fin de archivo
    
    # Error
    ERROR = auto()


class Token:
    """Representa un token con su tipo, valor léxico y posición"""
    def __init__(self, token_type, lexeme, line, column):
        self.type = token_type
        self.lexeme = lexeme
        self.line = line
        self.column = column
    
    def __repr__(self):
        return f"Token({self.type.name}, '{self.lexeme}', {self.line}:{self.column})"
    
    def __str__(self):
        return self.__repr__()


# Palabras reservadas del lenguaje
KEYWORDS = {
    'if': TokenType.IF,
    'else': TokenType.ELSE,
    'end': TokenType.END,
    'while': TokenType.WHILE,
    'loop': TokenType.LOOP,
    'fun': TokenType.FUN,
    'return': TokenType.RETURN,
    'new': TokenType.NEW,
    'string': TokenType.STRING,
    'int': TokenType.INT,
    'char': TokenType.CHAR,
    'bool': TokenType.BOOL,
    'true': TokenType.TRUE,
    'false': TokenType.FALSE,
    'and': TokenType.AND,
    'or': TokenType.OR,
    'not': TokenType.NOT,
}