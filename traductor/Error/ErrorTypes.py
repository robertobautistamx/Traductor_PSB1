from dataclasses import dataclass
from enum import Enum, auto

class NivelError(Enum):
    WARNING=auto()
    ERROR=auto()
    FATAL=auto()

class FaseError(Enum):
    LEXICO= 'Lexico'
    SINTAXIS='Sintactico'
    SEMANTICO='Semenatico'
    RUNTIME='Ejecucion'

@dataclass
class ErrorCode:
    codigo: str
    descripcion: str
    nivel: NivelError
    fase: FaseError

#catalogos de errores lexicos
ERRORES_LEXICOS = {
    "UNKNOW_CHAR": ErrorCode("L001", "Caracter desconocido", NivelError.ERROR)
}

#catalogos de errores sintacticos (preparado para la siguiente fase)
ERRORES_SINTAXIS={
    "UN"
}
