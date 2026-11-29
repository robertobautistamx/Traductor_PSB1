"""
U2 A2: Práctica Extensión de Validadores Léxicos en Token
Script de pruebas: integra Scanner.py con TokenTypes.py y Token.py
y verifica los métodos auxiliares de validación de la clase Token.
"""

import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "Scanner")))

from Scanner import Scanner
from Token import Token
from TokenTypes import TokenType
from error_handler import ErrorHandler
from error_reporter import ErrorReporter

CODIGO_FUENTE = '''// Programa de prueba del analizador léxico
lado = 100;
si lado >= 50 y lado != 0 entonces
    avanzar(lado * 2 + 10)
sino
    retroceder(lado / 2 - 5)
fin_si
mientras lado > 0 o !verdadero
    girar 90
    lado = lado % 7
fin_mientras
para i = 1 : 4
    puntos = [1.5, 2, 3]
    escribir { "hola" }
fin_para
repetir 3
    si lado <= 10 entonces derecha 45 fin_si
fin_repetir
a == b; c < d.
'''

def clasificar(token: Token) -> str:
    """Devuelve la categoría léxica usando los validadores de Token."""
    if token.is_arithmetic_operator():
        return "Operador aritmético"
    if token.is_comparison_operator():
        return "Operador de comparación"
    if token.is_logical_operator():
        return "Operador lógico"
    if token.is_asignacion():
        return "Asignación"
    if token.is_grouping():
        return "Símbolo de agrupación"
    if token.is_delimiter():
        return "Delimitador"
    if token.is_closing_keyword():
        return "Palabra clave de cierre"
    if token.is_keyword():
        return "Palabra clave"
    if token.is_sentence():
        return "Sentencia Turtle"
    if token.is_numeric():
        return "Número"
    if token.is_string():
        return "Cadena"
    if token.is_boolean():
        return "Booleano"
    if token.is_identifier():
        return "Identificador"
    return "Otro"


def mostrar_tokens(tokens):
    """Imprime una tabla con cada token y su clasificación."""
    print(f"\n{'LÍNEA':<6}{'COL':<5}{'TIPO':<16}{'LEXEMA':<16}CATEGORÍA")
    print("-" * 70)
    for t in tokens:
        if t.type in (TokenType.NUEVA_LINEA, TokenType.EOF):
            continue
        print(f"{t.linea:<6}{t.columna:<5}{t.type.name:<16}{str(t.value):<16}{clasificar(t)}")

CASOS = {
    "Operadores aritméticos": [
        ("+", TokenType.SUMA, Token.is_arithmetic_operator, Token.is_suma),
        ("-", TokenType.RESTA, Token.is_arithmetic_operator, Token.is_resta),
        ("*", TokenType.MULTIPLICACION, Token.is_arithmetic_operator, Token.is_multiplicacion),
        ("/", TokenType.DIVISION, Token.is_arithmetic_operator, Token.is_division),
        ("%", TokenType.MODULO, Token.is_arithmetic_operator, Token.is_modulo),
    ],
    "Operadores de comparación": [
        ("==", TokenType.IGUAL, Token.is_comparison_operator, Token.is_igual),
        ("!=", TokenType.DIFERENTE, Token.is_comparison_operator, Token.is_diferente),
        ("<", TokenType.MENOR, Token.is_comparison_operator, Token.is_menor),
        (">", TokenType.MAYOR, Token.is_comparison_operator, Token.is_mayor),
        ("<=", TokenType.MENOR_IGUAL, Token.is_comparison_operator, Token.is_menor_igual),
        (">=", TokenType.MAYOR_IGUAL, Token.is_comparison_operator, Token.is_mayor_igual),
    ],
    "Operadores lógicos": [
        ("y", TokenType.AND, Token.is_logical_operator, Token.is_and),
        ("o", TokenType.OR, Token.is_logical_operator, Token.is_or),
        ("!", TokenType.NOT, Token.is_logical_operator, Token.is_not),
    ],
    "Símbolos de agrupación": [
        ("(", TokenType.PAREN_IZQ, Token.is_grouping, Token.is_paren_izq),
        (")", TokenType.PAREN_DER, Token.is_grouping, Token.is_paren_der),
        ("{", TokenType.LLAVE_IZQ, Token.is_grouping, Token.is_llave_izq),
        ("}", TokenType.LLAVE_DER, Token.is_grouping, Token.is_llave_der),
        ("[", TokenType.CORCHETE_IZQ, Token.is_grouping, Token.is_corchete_izq),
        ("]", TokenType.CORCHETE_DER, Token.is_grouping, Token.is_corchete_der),
    ],
    "Delimitadores": [
        (",", TokenType.COMA, Token.is_delimiter, Token.is_coma),
        (".", TokenType.PUNTO, Token.is_delimiter, Token.is_punto),
        (";", TokenType.PUNTO_COMA, Token.is_delimiter, Token.is_punto_coma),
        (":", TokenType.DOSPUNTOS, Token.is_delimiter, Token.is_dospuntos),
    ],
    "Palabras clave de cierre": [
        ("fin_si", TokenType.FIN_SI, Token.is_closing_keyword, Token.is_end_if),
        ("fin_mientras", TokenType.FIN_MIENTRAS, Token.is_closing_keyword, Token.is_end_while),
        ("fin_para", TokenType.FIN_PARA, Token.is_closing_keyword, Token.is_end_for),
        ("fin_repetir", TokenType.FIN_REPETIR, Token.is_closing_keyword, Token.is_end_repeat),
    ],
}

def escanear_lexema(lexema: str) -> Token:
    """Escanea un lexema aislado con el Scanner y devuelve el primer token."""
    tokens = Scanner(lexema, ErrorHandler()).scan_tokens()
    return tokens[0]

def ejecutar_pruebas() -> bool:
    """Ejecuta los casos de prueba y devuelve True si todos pasan."""
    total = 0
    aprobadas = 0
    for categoria, casos in CASOS.items():
        print(f"\n[{categoria}]")
        for lexema, tipo_esperado, valida_categoria, valida_individual in casos:
            total += 1
            token = escanear_lexema(lexema)
            ok = (token.type == tipo_esperado
                  and valida_categoria(token)
                  and valida_individual(token))
            aprobadas += ok
            estado = "OK  " if ok else "FALLA"
            print(f"  {estado} {lexema!r:<15} -> {token.type.name:<14} "
                  f"{valida_categoria.__name__}() / {valida_individual.__name__}()")

    print("\n[Registro de palabras de cierre en Scanner.keywords]")
    keywords = Scanner("").keywords
    for palabra, tipo in [("fin_si", TokenType.FIN_SI), ("fin_mientras", TokenType.FIN_MIENTRAS),
                          ("fin_para", TokenType.FIN_PARA), ("fin_repetir", TokenType.FIN_REPETIR)]:
        total += 1
        ok = keywords.get(palabra) == tipo
        aprobadas += ok
        print(f"  {'OK  ' if ok else 'FALLA'} '{palabra}' -> {tipo.name}")

    print("\n[Casos negativos]")
    negativos = [
        ("=", Token.is_arithmetic_operator),
        ("si", Token.is_closing_keyword),
        ("fin_si", Token.is_operator),
        ("(", Token.is_delimiter),
    ]
    for lexema, validador in negativos:
        total += 1
        ok = not validador(escanear_lexema(lexema))
        aprobadas += ok
        print(f"  {'OK  ' if ok else 'FALLA'} {lexema!r} NO es {validador.__name__}()")

    print(f"\nResultado de pruebas: {aprobadas}/{total} aprobadas")
    return aprobadas == total


def main():
    print("=== U2 A2: ANÁLISIS LÉXICO ===")

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner con el código fuente y el manejador de errores
    scanner = Scanner(CODIGO_FUENTE, error_handler)

    # 3. Escanear tokens
    tokens = scanner.scan_tokens()

    # 4. Mostrar tokens clasificados con los validadores de Token
    print("\n=== TOKENS GENERADOS ===")
    mostrar_tokens(tokens)

    # 5. Mostrar errores y advertencias con contexto
    ErrorReporter.print_errors(error_handler.errores, error_handler.warnings,
                               source_code=CODIGO_FUENTE)

    # 6. Pruebas automáticas de los validadores
    print("\n=== PRUEBAS DE VALIDADORES ===")
    todas_ok = ejecutar_pruebas()

    # 7. Prueba de manejo de errores con un carácter no reconocido
    print("\n=== PRUEBA DE ERROR LÉXICO ===")
    codigo_error = "avanzar 10 @ 5"
    eh_error = ErrorHandler()
    Scanner(codigo_error, eh_error).scan_tokens()
    ErrorReporter.print_errors(eh_error.errores, eh_error.warnings, source_code=codigo_error)

    # 8. Resumen
    if error_handler.has_errores or not todas_ok:
        print("\nEl análisis léxico encontró problemas.")
    else:
        print("\nAnálisis léxico completado sin errores. Todos los validadores funcionan.")


if __name__ == "__main__":
    main()
