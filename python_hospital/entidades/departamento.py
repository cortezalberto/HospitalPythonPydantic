"""
Clase Departamento para organizar el hospital por especialidades.

[HU-02] Gestión de departamentos
RN-02.1: La especialidad del departamento es inmutable
RN-02.2: Solo se pueden asignar médicos con especialidad compatible
RN-02.3: Un departamento debe tener al menos una sala
"""

from typing import List, Optional, TYPE_CHECKING, Any
from pydantic import BaseModel, Field, field_validator

from .especialidad_medica import EspecialidadMedica
from .sala import Sala

if TYPE_CHECKING:
    from .hospital import Hospital
    from .medico import Medico


class Departamento(BaseModel):
    """
    Representa un departamento del hospital organizado por especialidad médica.

    Attributes:
        nombre: Nombre del departamento
        especialidad: Especialidad médica del departamento (inmutable)
        hospital: Hospital al que pertenece
        medicos: Lista de médicos asignados al departamento
        salas: Lista de salas del departamento
    """

    nombre: str = Field(..., min_length=1)
    especialidad: EspecialidadMedica
    hospital: Optional[Any] = Field(default=None, exclude=True)  # Hospital
    medicos: List[Any] = Field(default_factory=list, exclude=True)  # List[Medico]
    salas: List[Sala] = Field(default_factory=list, exclude=True)

    @field_validator('nombre')
    @classmethod
    def validar_nombre(cls, v: str) -> str:
        """Valida y limpia el nombre del departamento."""
        if not v or not v.strip():
            raise ValueError("El nombre del departamento no puede ser nulo ni vacío")
        return v.strip()

    def set_hospital(self, hospital: 'Hospital') -> None:
        """
        Establece el hospital del departamento (relación bidireccional).

        Args:
            hospital: Hospital al que pertenece el departamento
        """
        object.__setattr__(self, 'hospital', hospital)

    def agregar_medico(self, medico: 'Medico') -> None:
        """
        Agrega un médico al departamento con validación de especialidad.

        [HU-02] RN-02.2: Solo se pueden asignar médicos con especialidad compatible

        Args:
            medico: Médico a agregar al departamento

        Raises:
            ValueError: Si el médico es nulo o si su especialidad no coincide
        """
        if not medico:
            raise ValueError("El médico no puede ser nulo")

        # [HU-02] RN-02.2: Validar que la especialidad coincida
        if medico.especialidad != self.especialidad:
            raise ValueError(
                f"La especialidad del médico ({medico.especialidad.get_descripcion()}) "
                f"no coincide con la del departamento ({self.especialidad.get_descripcion()})"
            )

        if medico not in self.medicos:
            self.medicos.append(medico)
            medico.set_departamento(self)

    def crear_sala(self, numero: str, tipo: str) -> Sala:
        """
        Crea y agrega una nueva sala al departamento.

        Args:
            numero: Número identificador de la sala
            tipo: Tipo de sala (consulta, cirugía, etc.)

        Returns:
            La sala creada

        Raises:
            ValueError: Si ya existe una sala con ese número
        """
        # Verificar que no exista una sala con el mismo número
        for sala in self.salas:
            if sala.numero == numero:
                raise ValueError(f"Ya existe una sala con el número '{numero}' en este departamento")

        sala = Sala(numero=numero, tipo=tipo)
        self.agregar_sala(sala)
        return sala

    def agregar_sala(self, sala: Sala) -> None:
        """
        Agrega una sala existente al departamento.

        Args:
            sala: Sala a agregar

        Raises:
            ValueError: Si la sala es nula
        """
        if not sala:
            raise ValueError("La sala no puede ser nula")

        if sala not in self.salas:
            self.salas.append(sala)
            sala.set_departamento(self)

    def get_medicos(self) -> List['Medico']:
        """Retorna una copia de la lista de médicos (inmutable)."""
        return self.medicos.copy()

    def get_salas(self) -> List[Sala]:
        """Retorna una copia de la lista de salas (inmutable)."""
        return self.salas.copy()

    def get_especialidad(self) -> EspecialidadMedica:
        """Retorna la especialidad del departamento."""
        return self.especialidad

    def __str__(self) -> str:
        return (
            f"Departamento{{nombre='{self.nombre}', "
            f"especialidad={self.especialidad.get_descripcion()}, "
            f"medicos={len(self.medicos)}, salas={len(self.salas)}}}"
        )

    def __repr__(self) -> str:
        return (
            f"Departamento(nombre='{self.nombre}', "
            f"especialidad={self.especialidad.name})"
        )

    class Config:
        arbitrary_types_allowed = True
        validate_assignment = True