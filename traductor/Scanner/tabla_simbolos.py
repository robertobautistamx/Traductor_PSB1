"""
Módulo de Tabla de Símbolos para Compiladores e Intérpretes.

Soporta:
- Múltiples categorías de símbolos (variables, funciones, parámetros, tipos predefinidos).
- Manejo de ámbitos anidados (nested scopes) mediante jerarquía de tablas / pila de entornos.
- Detección de errores semánticos (redeclaraciones, uso de variables no declaradas).
- Impresión formateada del contenido de la tabla de símbolos.
"""

from enum import Enum, auto
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List


class CategoriaSimbolo(Enum):
    VARIABLE = auto()
    PARAMETRO = auto()
    FUNCION = auto()
    CONSTANTE = auto()
    TIPO = auto()


@dataclass
class Simbolo:
    """Clase base para representar una entrada en la Tabla de Símbolos."""
    nombre: str
    tipo: str
    categoria: CategoriaSimbolo
    ambito: int = 0
    linea: int = 0
    columna: int = 0
    direccion_memoria: Optional[int] = None
    valor: Any = None

    def __repr__(self) -> str:
        return (f"Simbolo(nombre='{self.nombre}', tipo='{self.tipo}', "
                f"cat={self.categoria.name}, ambito={self.ambito}, dir={self.direccion_memoria})")


@dataclass
class SimboloVariable(Simbolo):
    """Símbolo específico para variables o constantes."""
    es_constante: bool = False

    def __init__(self, nombre: str, tipo: str, ambito: int = 0, linea: int = 0, columna: int = 0,
                 direccion_memoria: Optional[int] = None, valor: Any = None, es_constante: bool = False):
        super().__init__(
            nombre=nombre,
            tipo=tipo,
            categoria=CategoriaSimbolo.CONSTANTE if es_constante else CategoriaSimbolo.VARIABLE,
            ambito=ambito,
            linea=linea,
            columna=columna,
            direccion_memoria=direccion_memoria,
            valor=valor
        )
        self.es_constante = es_constante


@dataclass
class SimboloFuncion(Simbolo):
    """Símbolo específico para funciones o procedimientos."""
    parametros: List[Simbolo] = field(default_factory=list)

    def __init__(self, nombre: str, tipo_retorno: str, parametros: Optional[List[Simbolo]] = None,
                 ambito: int = 0, linea: int = 0, columna: int = 0):
        super().__init__(
            nombre=nombre,
            tipo=tipo_retorno,
            categoria=CategoriaSimbolo.FUNCION,
            ambito=ambito,
            linea=linea,
            columna=columna
        )
        self.parametros = parametros if parametros is not None else []


class TablaSimbolos:
    """
    Representa un ámbito (scope) individual en la Tabla de Símbolos.
    Mantiene un enlace al ámbito padre para implementar la regla del bloque más cercano.
    """
    def __init__(self, nombre_ambito: str = "global", nivel_ambito: int = 0, padre: Optional['TablaSimbolos'] = None):
        self.nombre_ambito: str = nombre_ambito
        self.nivel_ambito: int = nivel_ambito
        self.padre: Optional['TablaSimbolos'] = padre
        self.simbolos: Dict[str, Simbolo] = {}

    def insertar(self, simbolo: Simbolo) -> bool:
        """
        Inserta un símbolo en el ámbito actual.
        Devuelve False si el símbolo ya existe en el mismo ámbito (redeclaración).
        """
        if simbolo.nombre in self.simbolos:
            return False
        simbolo.ambito = self.nivel_ambito
        self.simbolos[simbolo.nombre] = simbolo
        return True

    def buscar_ambito_actual(self, nombre: str) -> Optional[Simbolo]:
        """Busca un símbolo únicamente en el ámbito local actual."""
        return self.simbolos.get(nombre)

    def buscar(self, nombre: str) -> Optional[Simbolo]:
        """
        Busca un símbolo comenzando en el ámbito actual y ascendiendo hacia
        los ámbitos envolventes (padres) hasta llegar al ámbito global.
        """
        ambito_actual: Optional['TablaSimbolos'] = self
        while ambito_actual is not None:
            simbolo = ambito_actual.buscar_ambito_actual(nombre)
            if simbolo is not None:
                return simbolo
            ambito_actual = ambito_actual.padre
        return None

    def imprimir(self, recursivo: bool = False) -> None:
        """Visualiza el contenido de la tabla de símbolos."""
        print(f"\n--- TABLA DE SÍMBOLOS [Ámbito: '{self.nombre_ambito}' | Nivel: {self.nivel_ambito}] ---")
        if not self.simbolos:
            print("  (Ámbito vacío)")
        else:
            print(f"  {'NOMBRE':<15} | {'CATEGORÍA':<12} | {'TIPO':<10} | {'ÁMBITO':<7} | {'DIR_MEM':<8} | {'VALOR':<10}")
            print("  " + "-" * 75)
            for nombre, sym in self.simbolos.items():
                cat_str = sym.categoria.name
                dir_str = str(sym.direccion_memoria) if sym.direccion_memoria is not None else "-"
                val_str = str(sym.valor) if sym.valor is not None else "-"
                print(f"  {sym.nombre:<15} | {cat_str:<12} | {sym.tipo:<10} | {sym.ambito:<7} | {dir_str:<8} | {val_str:<10}")

        if recursivo and self.padre:
            self.padre.imprimir(recursivo=True)


class GestorTablaSimbolos:
    """
    Administra la pila de ámbitos durante el análisis del compilador.
    Facilita las operaciones de abrir/cerrar bloques y tipos nativos predefinidos.
    """
    def __init__(self):
        self.ambito_global = TablaSimbolos(nombre_ambito="global", nivel_ambito=0)
        self.ambito_actual: TablaSimbolos = self.ambito_global
        self._contador_direcciones: int = 1000  # Offset de memoria simulado
        self._inicializar_tipos_base()

    def _inicializar_tipos_base(self):
        """Registra tipos de datos primitivos en el ámbito global."""
        tipos_primitivos = ["int", "float", "bool", "string", "void"]
        for t in tipos_primitivos:
            sym_tipo = Simbolo(nombre=t, tipo="tipo_base", categoria=CategoriaSimbolo.TIPO, ambito=0)
            self.ambito_global.insertar(sym_tipo)

    def abrir_ambito(self, nombre_bloque: str) -> TablaSimbolos:
        """Crea un nuevo ámbito hijo y lo establece como el ámbito actual."""
        nuevo_nivel = self.ambito_actual.nivel_ambito + 1
        nuevo_ambito = TablaSimbolos(
            nombre_ambito=nombre_bloque,
            nivel_ambito=nuevo_nivel,
            padre=self.ambito_actual
        )
        self.ambito_actual = nuevo_ambito
        return nuevo_ambito

    def cerrar_ambito(self) -> Optional[TablaSimbolos]:
        """Regresa al ámbito padre del ámbito actual."""
        if self.ambito_actual.padre is not None:
            self.ambito_actual = self.ambito_actual.padre
        return self.ambito_actual

    def declarar_variable(self, nombre: str, tipo: str, linea: int = 0, columna: int = 0, valor: Any = None) -> SimboloVariable:
        """Declara una variable en el ámbito actual asignándole una dirección de memoria."""
        # Verificar redeclaración en el mismo ámbito
        if self.ambito_actual.buscar_ambito_actual(nombre):
            raise ValueError(f"Error Semántico (Línea {linea}): Identificador '{nombre}' ya declarado en el ámbito '{self.ambito_actual.nombre_ambito}'.")

        # Verificar que el tipo de dato exista
        if not self.ambito_actual.buscar(tipo):
            raise ValueError(f"Error Semántico (Línea {linea}): Tipo de dato '{tipo}' desconocido.")

        dir_mem = self._contador_direcciones
        self._contador_direcciones += 4  # Asignamos 4 bytes por variable de ejemplo

        simbolo = SimboloVariable(
            nombre=nombre,
            tipo=tipo,
            ambito=self.ambito_actual.nivel_ambito,
            linea=linea,
            columna=columna,
            direccion_memoria=dir_mem,
            valor=valor
        )
        self.ambito_actual.insertar(simbolo)
        return simbolo

    def declarar_funcion(self, nombre: str, tipo_retorno: str, parametros: List[Simbolo] = None, linea: int = 0) -> SimboloFuncion:
        """Declara una función en el ámbito actual."""
        if self.ambito_actual.buscar_ambito_actual(nombre):
            raise ValueError(f"Error Semántico (Línea {linea}): Función '{nombre}' ya declarada en el ámbito actual.")

        simbolo_func = SimboloFuncion(
            nombre=nombre,
            tipo_retorno=tipo_retorno,
            parametros=parametros if parametros else [],
            ambito=self.ambito_actual.nivel_ambito,
            linea=linea
        )
        self.ambito_actual.insertar(simbolo_func)
        return simbolo_func

    def buscar_simbolo(self, nombre: str) -> Optional[Simbolo]:
        """Busca un símbolo desde el ámbito actual hacia los ámbitos envolventes."""
        return self.ambito_actual.buscar(nombre)


# --- PRUEBA Y EJEMPLO DE USO ---
if __name__ == "__main__":
    gestor = GestorTablaSimbolos()

    print("=== 1. Declaraciones Globales ===")
    gestor.declarar_variable("x", "int", linea=1, valor=10)
    gestor.declarar_variable("global_flag", "bool", linea=2, valor=True)
    
    # Declaración de función 'suma'
    p1 = Simbolo("a", "int", CategoriaSimbolo.PARAMETRO)
    p2 = Simbolo("b", "int", CategoriaSimbolo.PARAMETRO)
    gestor.declarar_funcion("suma", "int", parametros=[p1, p2], linea=4)

    print("Estado del Ámbito Global:")
    gestor.ambito_actual.imprimir()

    print("\n=== 2. Entrando a la función 'suma' ===")
    gestor.abrir_ambito("funcion_suma")
    gestor.declarar_variable("a", "int", linea=5, valor=5)  # Parámetro/variable local 'a'
    gestor.declarar_variable("b", "int", linea=5, valor=3)  # Parámetro/variable local 'b'
    gestor.declarar_variable("resultado", "int", linea=6)

    print("Estado del Ámbito de 'funcion_suma':")
    gestor.ambito_actual.imprimir()

    print("\n=== 3. Entrando a un bloque 'if' interno ===")
    gestor.abrir_ambito("bloque_if")
    gestor.declarar_variable("x", "string", linea=8, valor="Sombreando x global") # Sombra a 'x' global

    print("Estado del Ámbito 'bloque_if':")
    gestor.ambito_actual.imprimir()

    # Búsqueda demostrativa (Scoping)
    print("\n=== 4. Búsqueda de Símbolos desde 'bloque_if' ===")
    sym_x = gestor.buscar_simbolo("x")
    sym_a = gestor.buscar_simbolo("a")
    sym_flag = gestor.buscar_simbolo("global_flag")

    print(f"Búsqueda 'x'      -> Ámbito Nivel {sym_x.ambito}, Tipo: {sym_x.tipo}, Valor: {sym_x.valor}")
    print(f"Búsqueda 'a'      -> Ámbito Nivel {sym_a.ambito}, Tipo: {sym_a.tipo}, Valor: {sym_a.valor}")
    print(f"Búsqueda 'global_flag' -> Ámbito Nivel {sym_flag.ambito}, Tipo: {sym_flag.tipo}, Valor: {sym_flag.valor}")

    print("\n=== 5. Saliendo de ámbitos ===")
    gestor.cerrar_ambito()  # Cierra bloque_if
    print(f"Ámbito actual retornado a: '{gestor.ambito_actual.nombre_ambito}'")
    gestor.cerrar_ambito()  # Cierra funcion_suma
    print(f"Ámbito actual retornado a: '{gestor.ambito_actual.nombre_ambito}'")
