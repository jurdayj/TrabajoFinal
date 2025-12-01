"""
parser.py
Parser recursivo descendente LL(1) para el lenguaje Mini-0
"""

import sys
from tokens import Token, TokenType
from lexer import Lexer


class Parser:
    """
    Analizador sintáctico recursivo descendente para Mini-0
    """

    def __init__(self, tokens):
        # (1) Inicializamos la lista de tokens y el puntero actual
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos] if self.tokens else None
        self.errors = []

        # Contadores para resumen de éxito
        self.funciones_count = 0
        self.globales_count = 0

        # Modo verbose
        self.verbose = False

    def error(self, message):
        """(2) Reporta un error sintáctico y lo registra"""
        error_msg = f"Error sintáctico en línea {self.current_token.line}, columna {self.current_token.column}: {message}"
        print(error_msg, file=sys.stderr)
        self.errors.append(error_msg)

    def advance(self):
        if self.verbose:
            print(f"[VERBOSE] Consumido token: {self.current_token}")

        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = Token(TokenType.EOF, "", 0, 0)

    def peek(self, offset=1):
        """(4) Observa un token adelante sin avanzar"""
        peek_pos = self.pos + offset
        if peek_pos < len(self.tokens):
            return self.tokens[peek_pos]
        return Token(TokenType.EOF, "", 0, 0)

    def match(self, expected_type):
        """(5) Verifica y consume un token esperado"""
        if self.current_token.type == expected_type:
            self.advance()
            return True
        else:
            self.error(
                f"Se esperaba {expected_type.name}, pero se encontró {self.current_token.type.name} ('{self.current_token.lexeme}')"
            )
            return False

    def synchronize(self, sync_tokens):
        """(6) Recuperación de errores: sincroniza en tokens clave"""
        while (
            self.current_token.type not in sync_tokens
            and self.current_token.type != TokenType.EOF
        ):
            self.advance()

    def log(self, message):
        """Imprime información adicional en modo verbose"""
        if self.verbose:
            print(f"[VERBOSE] {message}")

    # ========================================================================
    # FUNCIONES DE PARSING (una por cada no terminal)
    # ========================================================================

    def parse_programa(self):
        """(7) programa → nls decl programa'"""

        # Registrar la regla LL(1)
        self.log("Regla: programa → nls decl programa'")

        # (8) Saltar saltos de línea iniciales opcionales
        self.parse_nls()

        # (9) Debe haber al menos una declaración
        if self.current_token.type not in [TokenType.FUN, TokenType.ID]:
            self.error("Se esperaba una declaración (función o variable global)")
            return False

        self.parse_decl()
        self.parse_programa_prime()

        # Verificar fin de archivo
        if self.current_token.type != TokenType.EOF:
            self.error("Se esperaba fin de archivo")
            return False

        return True

    def parse_programa_prime(self):
        """(11) programa' → decl programa' | ε"""

        self.log("Regla: programa' → decl programa' | ε")

        # (12) Mientras haya declaraciones, las procesamos
        while self.current_token.type in [TokenType.FUN, TokenType.ID]:
            self.parse_decl()

    def parse_nls(self):
        """(13) nls → NL nls | ε"""
        # (14) Consumir cero o más saltos de línea
        while self.current_token.type == TokenType.NL:
            self.advance()

    def parse_nl(self):
        """(15) nl → NL nl'"""
        # (16) Debe haber al menos un salto de línea
        if not self.match(TokenType.NL):
            return False
        self.parse_nl_prime()
        return True

    def parse_nl_prime(self):
        """(17) nl' → NL nl' | ε"""
        # (18) Consumir saltos de línea adicionales
        while self.current_token.type == TokenType.NL:
            self.advance()

    def parse_decl(self):
        """(19) decl → funcion | global"""

        # Registrar la regla LL(1)
        self.log("Regla: decl → funcion | global")

        # (20) Decidir entre función o variable global
        if self.current_token.type == TokenType.FUN:
            self.parse_funcion()
        elif self.current_token.type == TokenType.ID:
            self.parse_global()
        else:
            self.error("Se esperaba 'fun' o un identificador")
            self.synchronize([TokenType.FUN, TokenType.ID, TokenType.EOF])

    def parse_global(self):
        """(21) global → declvar nl"""

        # Registrar la regla LL(1)
        self.log("Regla: global → declvar nl")

        self.parse_declvar()

        # Registrar variable global correctamente contada
        self.globales_count += 1

        self.parse_nl()

    def parse_funcion(self):
        """(22) funcion → FUN ID LPAREN params RPAREN tipo_opt nl bloque END nl"""

        # Registrar la regla LL(1)
        self.log(
            "Regla: funcion → FUN ID LPAREN params RPAREN tipo_opt nl bloque END nl"
        )

        # (23) Verificar palabra clave 'fun'
        if not self.match(TokenType.FUN):
            return False

        # (24) Nombre de la función
        if not self.match(TokenType.ID):
            return False

        # (25) Paréntesis de apertura
        if not self.match(TokenType.LPAREN):
            return False

        # (26) Parámetros
        self.parse_params()

        # (27) Paréntesis de cierre
        if not self.match(TokenType.RPAREN):
            return False

        # (28) Tipo de retorno opcional
        self.parse_tipo_opt()

        # (29) Salto de línea
        self.parse_nl()

        # (30) Cuerpo de la función
        self.parse_bloque()

        # (31) Palabra clave 'end'
        if not self.match(TokenType.END):
            self.synchronize([TokenType.NL, TokenType.FUN, TokenType.ID])
            return False

        # (32) Salto de línea solo si no estamos en EOF
        if self.current_token.type != TokenType.EOF:
            self.parse_nl()

        # Registrar función correctamente contada
        self.funciones_count += 1

        return True

    def parse_tipo_opt(self):
        """(33) tipo_opt → COLON tipo | ε"""
        # (34) Si hay dos puntos, esperamos un tipo
        if self.current_token.type == TokenType.COLON:
            self.advance()
            self.parse_tipo()

    def parse_bloque(self):
        """bloque → bloque_vars bloque_cmds"""
        self.parse_bloque_vars()
        self.parse_bloque_cmds()

    def parse_bloque_vars(self):
        """(bloque_vars) Maneja declaraciones de variables dentro de un bloque"""

        # Solo es declaración si hay "ID :"
        while (
            self.current_token.type == TokenType.ID
            and self.peek().type == TokenType.COLON
        ):
            self.parse_declvar()
            self.parse_nl()

    def parse_bloque_vars(self):
        """Declaraciones dentro del bloque (solo si hay ID seguido de :)"""
        while (
            self.current_token.type == TokenType.ID
            and self.peek().type == TokenType.COLON
        ):
            self.parse_declvar()
            self.parse_nl()

    def parse_bloque_cmds(self):
        """(42) bloque_cmds → comando nl bloque_cmds | ε"""
        # (43) Mientras haya comandos
        while self.current_token.type in [
            TokenType.IF,
            TokenType.WHILE,
            TokenType.ID,
            TokenType.RETURN,
        ]:
            self.parse_comando()
            self.parse_nl()

    def parse_params(self):
        """(44) params → ε | parametro params'"""
        # (45) Si hay un identificador, hay parámetros
        if self.current_token.type == TokenType.ID:
            self.parse_parametro()
            self.parse_params_prime()

    def parse_params_prime(self):
        """(46) params' → COMMA parametro params' | ε"""
        # (47) Mientras haya comas, hay más parámetros
        while self.current_token.type == TokenType.COMMA:
            self.advance()
            self.parse_parametro()

    def parse_parametro(self):
        """(48) parametro → ID COLON tipo"""
        # (49) Nombre del parámetro
        if not self.match(TokenType.ID):
            return False
        # (50) Dos puntos
        if not self.match(TokenType.COLON):
            return False
        # (51) Tipo del parámetro
        self.parse_tipo()
        return True

    def parse_tipo(self):
        """
        tipo → tipobase | '[' ']' tipo
        tipobase → INT | BOOL | CHAR | STRING
        """

        # CASO 1: tipo arreglo: []tipo
        if self.current_token.type == TokenType.LBRACKET:
            # consumir []
            self.match(TokenType.LBRACKET)
            self.match(TokenType.RBRACKET)

            # después de [] debe venir otro tipo
            self.parse_tipo()
            return True

        # CASO 2: tipo base
        elif self.current_token.type in (
            TokenType.INT,
            TokenType.BOOL,
            TokenType.CHAR,
            TokenType.STRING,
        ):
            self.match(self.current_token.type)
            return True

        else:
            self.error("Se esperaba un tipo (int, bool, char, string o []tipo)")
            return False

    def parse_tipo_array(self):
        """(55) tipo_array → LBRACKET RBRACKET tipo_array | ε"""
        # (56) Mientras haya corchetes, es un arreglo
        while self.current_token.type == TokenType.LBRACKET:
            self.advance()
            if not self.match(TokenType.RBRACKET):
                return False

    def parse_tipobase(self):
        """(57) tipobase → INT | BOOL | CHAR | STRING"""
        # (58) Verificar que sea un tipo válido
        if self.current_token.type in [
            TokenType.INT,
            TokenType.BOOL,
            TokenType.CHAR,
            TokenType.STRING,
        ]:
            self.advance()
            return True
        else:
            self.error(f"Se esperaba un tipo (int, bool, char, string)")
            return False

    def parse_declvar(self):
        """(59) declvar → ID COLON tipo"""

        # Registrar regla
        self.log("Regla: declvar → ID COLON tipo")

        # (60) Nombre de la variable
        if not self.match(TokenType.ID):
            return False

        # (61) Dos puntos
        if not self.match(TokenType.COLON):
            return False

        # (62) Tipo de la variable
        self.parse_tipo()

        return True

    def parse_comando(self):
        """(63) comando → cmdif | cmdwhile | cmdatrib | cmdreturn | llamada"""
        # (64) Decidir qué tipo de comando es
        if self.current_token.type == TokenType.IF:
            self.parse_cmdif()
        elif self.current_token.type == TokenType.WHILE:
            self.parse_cmdwhile()
        elif self.current_token.type == TokenType.RETURN:
            self.parse_cmdreturn()
        elif self.current_token.type == TokenType.ID:
            # (65) Distinguir entre asignación y llamada a función
            next_tok = self.peek()
            if next_tok.type == TokenType.LPAREN:
                self.parse_llamada()
            else:
                self.parse_cmdatrib()
        else:
            self.error(
                "Se esperaba un comando (if, while, return, asignación o llamada)"
            )
            self.synchronize(
                [TokenType.NL, TokenType.END, TokenType.LOOP, TokenType.ELSE]
            )

    def parse_cmdif(self):
        """(66) cmdif → IF exp nl bloque cmdif_else END"""

        # Registrar regla LL(1)
        self.log("Regla: cmdif → IF exp nl bloque cmdif_else END")

        # (67) Palabra clave 'if'
        if not self.match(TokenType.IF):
            return False

        # (68) Condición
        self.parse_exp()

        # (69) Salto de línea
        self.parse_nl()

        # (70) Bloque then
        self.parse_bloque()

        # (71) Posibles else / else if
        self.parse_cmdif_else()

        # (72) Palabra clave 'end'
        if not self.match(TokenType.END):
            self.synchronize([TokenType.NL])
            return False

        return True

    def parse_cmdif_else(self):
        """(73) cmdif_else → ELSE IF exp nl bloque cmdif_else | ELSE nl bloque | ε"""
        # (74) Si hay 'else'
        if self.current_token.type == TokenType.ELSE:
            self.advance()
            # (75) Verificar si es 'else if' o 'else'
            if self.current_token.type == TokenType.IF:
                self.advance()
                self.parse_exp()
                self.parse_nl()
                self.parse_bloque()
                self.parse_cmdif_else()  # Recursión para más else if
            else:
                # (76) 'else' simple
                self.parse_nl()
                self.parse_bloque()

    def parse_cmdwhile(self):
        """(77) cmdwhile → WHILE exp nl bloque LOOP"""

        # Registrar regla LL(1)
        self.log("Regla: cmdwhile → WHILE exp nl bloque LOOP")

        # (78) Palabra clave 'while'
        if not self.match(TokenType.WHILE):
            return False

        # (79) Condición
        self.parse_exp()

        # (80) Salto de línea
        self.parse_nl()

        # (81) Cuerpo del bucle
        self.parse_bloque()

        # (82) Palabra clave 'loop'
        if not self.match(TokenType.LOOP):
            self.synchronize([TokenType.NL])
            return False

        return True

    def parse_cmdatrib(self):
        """(83) cmdatrib → var EQ exp"""

        # Registrar regla
        self.log("Regla: cmdatrib → var EQ exp")

        # (84) Variable destino
        self.parse_var()

        # (85) Operador de asignación
        if not self.match(TokenType.EQ):
            return False

        # (86) Expresión a asignar
        self.parse_exp()

        return True

    def parse_cmdreturn(self):
        """(87) cmdreturn → RETURN exp_opt"""

        # Registrar la regla LL(1)
        self.log("Regla: cmdreturn → RETURN exp_opt")

        # (88) Palabra clave 'return'
        if not self.match(TokenType.RETURN):
            return False

        # (89) Expresión opcional
        self.parse_exp_opt()

        return True

    def parse_exp_opt(self):
        """(90) exp_opt → exp | ε"""
        # (91) Si el siguiente token puede iniciar una expresión
        if self.current_token.type in [
            TokenType.NOT,
            TokenType.MINUS,
            TokenType.LITNUMERAL,
            TokenType.LITSTRING,
            TokenType.TRUE,
            TokenType.FALSE,
            TokenType.ID,
            TokenType.NEW,
            TokenType.LPAREN,
        ]:
            self.parse_exp()

    def parse_llamada(self):
        """(92) llamada → ID LPAREN listaexp RPAREN"""

        # Registrar regla
        self.log("Regla: llamada → ID LPAREN listaexp RPAREN")

        # (93) Nombre de la función
        if not self.match(TokenType.ID):
            return False

        # (94) Paréntesis de apertura
        if not self.match(TokenType.LPAREN):
            return False

        # (95) Lista de argumentos
        self.parse_listaexp()

        # (96) Paréntesis de cierre
        if not self.match(TokenType.RPAREN):
            return False

        return True

    def parse_listaexp(self):
        """(97) listaexp → ε | exp listaexp'"""
        # (98) Si hay una expresión
        if self.current_token.type in [
            TokenType.NOT,
            TokenType.MINUS,
            TokenType.LITNUMERAL,
            TokenType.LITSTRING,
            TokenType.TRUE,
            TokenType.FALSE,
            TokenType.ID,
            TokenType.NEW,
            TokenType.LPAREN,
        ]:
            self.parse_exp()
            self.parse_listaexp_prime()

    def parse_listaexp_prime(self):
        """(99) listaexp' → COMMA exp listaexp' | ε"""
        # (100) Mientras haya comas, hay más argumentos
        while self.current_token.type == TokenType.COMMA:
            self.advance()
            self.parse_exp()

    def parse_var(self):
        """(101) var → ID var'"""
        # (102) Nombre de la variable
        if not self.match(TokenType.ID):
            return False

        # (103) Posibles índices de arreglo
        self.parse_var_prime()
        return True

    def parse_var_prime(self):
        """(104) var' → LBRACKET exp RBRACKET var' | ε"""
        # (105) Mientras haya corchetes, hay indexación
        while self.current_token.type == TokenType.LBRACKET:
            self.advance()
            self.parse_exp()
            if not self.match(TokenType.RBRACKET):
                return False

    # ========================================================================
    # EXPRESIONES CON PRECEDENCIA
    # ========================================================================

    def parse_exp(self):
        """(106) exp → exp_or"""
        self.parse_exp_or()

    def parse_exp_or(self):
        """(107) exp_or → exp_and exp_or'"""
        self.parse_exp_and()
        self.parse_exp_or_prime()

    def parse_exp_or_prime(self):
        """(108) exp_or' → OR exp_and exp_or' | ε"""
        while self.current_token.type == TokenType.OR:
            self.advance()
            self.parse_exp_and()

    def parse_exp_and(self):
        """(109) exp_and → exp_eq exp_and'"""
        self.parse_exp_eq()
        self.parse_exp_and_prime()

    def parse_exp_and_prime(self):
        """(110) exp_and' → AND exp_eq exp_and' | ε"""
        while self.current_token.type == TokenType.AND:
            self.advance()
            self.parse_exp_eq()

    def parse_exp_eq(self):
        """(111) exp_eq → exp_rel exp_eq'"""
        self.parse_exp_rel()
        self.parse_exp_eq_prime()

    def parse_exp_eq_prime(self):
        """(112) exp_eq' → EQ exp_rel exp_eq' | NE exp_rel exp_eq' | ε"""
        while self.current_token.type in [TokenType.EQ, TokenType.NE]:
            self.advance()
            self.parse_exp_rel()

    def parse_exp_rel(self):
        """(113) exp_rel → exp_add exp_rel'"""
        self.parse_exp_add()
        self.parse_exp_rel_prime()

    def parse_exp_rel_prime(self):
        """(114) exp_rel' → LT exp_add exp_rel' | GT exp_add exp_rel' | LE exp_add exp_rel' | GE exp_add exp_rel' | ε"""
        while self.current_token.type in [
            TokenType.LT,
            TokenType.GT,
            TokenType.LE,
            TokenType.GE,
        ]:
            self.advance()
            self.parse_exp_add()

    def parse_exp_add(self):
        """(115) exp_add → exp_mult exp_add'"""
        self.parse_exp_mult()
        self.parse_exp_add_prime()

    def parse_exp_add_prime(self):
        """(116) exp_add' → PLUS exp_mult exp_add' | MINUS exp_mult exp_add' | ε"""
        while self.current_token.type in [TokenType.PLUS, TokenType.MINUS]:
            self.advance()
            self.parse_exp_mult()

    def parse_exp_mult(self):
        """(117) exp_mult → exp_unary exp_mult'"""
        self.parse_exp_unary()
        self.parse_exp_mult_prime()

    def parse_exp_mult_prime(self):
        """(118) exp_mult' → MULT exp_unary exp_mult' | DIV exp_unary exp_mult' | ε"""
        while self.current_token.type in [TokenType.MULT, TokenType.DIV]:
            self.advance()
            self.parse_exp_unary()

    def parse_exp_unary(self):
        """(119) exp_unary → NOT exp_unary | MINUS exp_unary | exp_primary"""
        if self.current_token.type == TokenType.NOT:
            self.advance()
            self.parse_exp_unary()
        elif self.current_token.type == TokenType.MINUS:
            self.advance()
            self.parse_exp_unary()
        else:
            self.parse_exp_primary()

    def parse_exp_primary(self):
        """(120) exp_primary → LITNUMERAL | LITSTRING | TRUE | FALSE | var | NEW [...] tipo | (exp) | llamada"""

        # Registrar regla
        self.log("Regla: exp_primary")

        # (121) Literales numéricos
        if self.current_token.type == TokenType.LITNUMERAL:
            self.advance()

        # (122) Literales string
        elif self.current_token.type == TokenType.LITSTRING:
            self.advance()

        # (123) Booleanos
        elif self.current_token.type == TokenType.TRUE:
            self.advance()
        elif self.current_token.type == TokenType.FALSE:
            self.advance()

        # (124) Creación de arreglo con new
        elif self.current_token.type == TokenType.NEW:
            self.match(TokenType.NEW)

            self.match(TokenType.LBRACKET)
            self.parse_exp()
            self.match(TokenType.RBRACKET)

            # Tipo base obligatorio
            self.parse_tipo()

            # Arreglos múltiples: [][][]
            while self.current_token.type == TokenType.LBRACKET:
                self.match(TokenType.LBRACKET)
                self.match(TokenType.RBRACKET)

            return True

        # (125) Expresión entre paréntesis
        elif self.current_token.type == TokenType.LPAREN:
            self.advance()
            self.parse_exp()
            if not self.match(TokenType.RPAREN):
                return False

        # (126) Variable o llamada
        elif self.current_token.type == TokenType.ID:
            next_tok = self.peek()
            if next_tok.type == TokenType.LPAREN:
                self.parse_llamada()
            else:
                self.parse_var()

        else:
            self.error(
                f"Se esperaba una expresión, pero se encontró {self.current_token.type.name}"
            )
            return False

        return True

    # ========================================================================
    # MÉTODO PRINCIPAL DE ANÁLISIS
    # ========================================================================

    def parse(self):
        """(127) Inicia el análisis sintáctico completo"""
        # (128) Comenzar desde el símbolo inicial 'programa'
        self.parse_programa()

        # (129) Verificar si hubo errores
        if len(self.errors) > 0:
            print(
                f"\nAnálisis terminado con {len(self.errors)} error(es).",
                file=sys.stderr,
            )
            return False
        else:
            # Mensaje de éxito mejorado
            print("✓ Análisis sintáctico exitoso: el programa es válido.")
            print("------------------------------------------------------")
            print(f"• Tokens procesados       : {len(self.tokens)}")
            print(f"• Funciones reconocidas   : {self.funciones_count}")
            print(f"• Declaraciones globales  : {self.globales_count}")
            try:
                print(f"• Líneas del programa     : {self.tokens[-1].line}")
            except:
                pass
            print("• Se alcanzó EOF correctamente sin errores.")
            return True


def parse_file(filename):
    """(130) Función auxiliar para analizar un archivo Mini-0"""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            source_code = f.read()
    except FileNotFoundError:
        print(f"Error: No se pudo abrir el archivo '{filename}'", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error al leer el archivo: {e}", file=sys.stderr)
        sys.exit(1)

    # (131) Análisis léxico
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()

    # (132) Análisis sintáctico
    parser = Parser(tokens)
    success = parser.parse()

    # (133) Código de salida
    sys.exit(0 if success else 1)
