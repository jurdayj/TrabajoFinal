"""
main.py
Programa principal para el parser de Mini-0
"""

import sys
from parser import parse_file


def main():
    """
    Punto de entrada del parser Mini-0
    """
    # (1) Verificar que se proporcionó un archivo
    if len(sys.argv) < 2:
        print("Uso: python main.py <archivo.mini0>", file=sys.stderr)
        print(
            "Ejemplo: python main.py tests/valid/test01_simple.mini0", file=sys.stderr
        )
        sys.exit(1)

    # (2) Obtener el nombre del archivo
    filename = sys.argv[1]

    # (3) Iniciar el análisis
    print(f"Analizando archivo: {filename}")
    print("=" * 60)
    parse_file(filename)


if __name__ == "__main__":
    main()
