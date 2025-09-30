# CLAUDE.md - Sistema de Gestión Hospitalaria (Python)

Este archivo proporciona orientación a Claude Code (claude.ai/code) cuando trabaja con el código Python de este repositorio.

## Comandos

### Ejecución
```bash
# Ejecutar desde el directorio python_hospital
cd python_hospital
python main.py

# Ejecutar como módulo
python -m python_hospital.main
```

### Dependencias
- **Python**: 3.8 o superior
- **Bibliotecas externas**: Ninguna (solo stdlib)
- **Bibliotecas stdlib utilizadas**:
  - `dataclasses` (Python 3.7+)
  - `datetime`, `decimal`, `enum`
  - `typing`, `collections`, `threading`
  - `abc`, `re`

### Estructura del Proyecto

```
python_hospital/
├── entidades/          # Modelo de dominio (12 clases + 3 enums)
│   ├── tipo_sangre.py
│   ├── especialidad_medica.py
│   ├── estado_cita.py
│   ├── matricula.py
│   ├── persona.py      # Clase abstracta base
│   ├── paciente.py
│   ├── medico.py
│   ├── historia_clinica.py
│   ├── sala.py
│   ├── departamento.py
│   ├── hospital.py
│   └── cita.py
├── servicio/           # Capa de lógica de negocio
│   ├── cita_exception.py
│   ├── cita_service.py     # Protocol (interface)
│   └── cita_manager.py     # Implementación
├── main.py             # Punto de entrada principal
├── requirements.txt    # Dependencias (vacío, solo stdlib)
├── README.md           # Documentación de usuario
└── CLAUDE.md           # Este archivo
```

## Arquitectura y Estructura

### Modelo de Dominio Core

Este es un sistema de gestión hospitalaria construido alrededor de estas entidades principales:

#### Jerarquía de Gestión Hospitalaria
- **Hospital**: Entidad central que contiene departamentos y pacientes
- **Departamento**: Departamentos médicos especializados (Cardiología, Pediatría, Traumatología)
- **Sala**: Consultorios/salas de tratamiento dentro de los departamentos
- **Medico**: Doctores con especializaciones y matrículas profesionales
- **Paciente**: Pacientes con historias médicas e información de contacto
- **Persona**: Clase base abstracta para Medico y Paciente

#### Sistema de Citas
- **CitaManager**: Servicio principal que implementa CitaService para gestión de citas
- **Cita**: Entidades de cita que vinculan pacientes, doctores, salas y horarios
- **EstadoCita**: Estados de cita (PROGRAMADA, EN_CURSO, COMPLETADA, CANCELADA)

#### Registros Médicos
- **HistoriaClinica**: Historial médico con diagnósticos, tratamientos y alergias
- **EspecialidadMedica**: Especializaciones médicas (enum)
- **TipoSangre**: Clasificaciones de tipo sanguíneo (enum)

### Patrones de Diseño Clave

- **Service Pattern**: CitaService (Protocol) define contrato, CitaManager implementa lógica de negocio
- **Strategy Pattern**: Enums (TipoSangre, EspecialidadMedica, EstadoCita) encapsulan comportamiento
- **Template Method**: Persona como clase abstracta proporciona estructura común
- **Manager Pattern**: CitaManager centraliza lógica de citas con validación y persistencia

### Reglas de Validación

- **Programación de Citas**: No se puede programar en el pasado, requiere costo positivo
- **Disponibilidad del Doctor**: Ventana mínima de 2 horas entre citas
- **Disponibilidad de Sala**: Ventana mínima de 2 horas entre usos
- **Coincidencia de Especialidad**: La especialidad del doctor debe coincidir con el departamento de la sala

### Gestión de Datos

- **Almacenamiento en Memoria**: Usa diccionarios con locks para búsquedas rápidas
- **Persistencia CSV**: Las citas pueden guardarse/cargarse desde archivos CSV
- **Core Inmutable**: Uso de `@dataclass(frozen=True)` para datos esenciales con mutabilidad controlada

### Punto de Entrada

- **main.py**: Demostración completa incluyendo:
  - Configuración de hospital y departamentos
  - Registro de doctores y pacientes
  - Programación de citas con diferentes especialidades
  - Pruebas de persistencia de datos
  - Demostraciones de reglas de validación
  - Reportes de estadísticas del sistema

## Notas de Desarrollo

### Relaciones entre Entidades

- Asociaciones bidireccionales gestionadas cuidadosamente
- Hospital posee departamentos y pacientes
- Departamentos contienen doctores y salas
- Las citas crean referencias cruzadas entre todas las entidades
- **Importante**: Al agregar un Medico a un Departamento, la especialidad debe coincidir (`medico.especialidad == departamento.especialidad`)

### Detalles Clave de Implementación

- **HistoriaClinica**: Auto-generada con formato "HC-{DNI}-{AÑO}" cuando se crea Paciente
- **Validación de Matricula**: Debe seguir el patrón "MP-\d{4,6}" (ej: MP-12345)
- **Validación de DNI**: Debe ser de 7-8 dígitos solamente
- **Indexación de Cita**: Triple-indexada por Paciente, Medico y Sala para búsquedas O(1)
- **Formato CSV**: `DNI_Paciente,DNI_Medico,Numero_Sala,FechaHora,Costo,Estado,Observaciones`

### Soporte de Concurrencia

- `threading.Lock` usado en CitaManager para indexación thread-safe de citas
- Las colecciones retornan copias para prevenir modificación externa
- Sistema preparado para acceso concurrente

### Manejo de Errores

- **CitaException** (en paquete servicio/): Lanzada para violaciones de reglas de negocio relacionadas con citas
- Validación completa en creación de entidades y transiciones de estado
- Validación fail-fast en `__post_init__` de dataclasses
- Todos los Strings validados como no nulos y no vacíos después de trim()

### Trabajando con Citas

Cuando se programa una cita, CitaManager valida:
1. FechaHora está en el futuro
2. Costo es positivo (> 0)
3. Medico no tiene citas dentro de 2 horas
4. Sala no tiene citas dentro de 2 horas
5. Especialidad del Medico coincide con especialidad del Departamento de la Sala

### Persistencia CSV

- **Guardar**: `cita_manager.guardar_citas("filename.csv")` serializa todas las citas
- **Cargar**: `cita_manager.cargar_citas(filename, pacientes_map, medicos_map, salas_map)` requiere mapas de resolución de entidades
- Las comas en observaciones se escapan (reemplazadas por punto y coma)

### Anotaciones de Código con Historias de Usuario

Las clases clave incluyen comentarios docstring vinculando código a historias de usuario:
- Tags `[HU-XX]` referencian historias de usuario específicas
- Tags `RN-XX.X` referencian reglas de negocio dentro de cada historia
- Ejemplo en cita_manager.py:
  ```python
  # [HU-07] RN-07.1: Validar fecha futura
  # [HU-08] RN-08.1: Validar disponibilidad del médico
  ```
- Esto proporciona trazabilidad desde requerimientos hasta implementación

## Equivalencias Python vs Java

| Concepto Java | Equivalente Python | Notas |
|---------------|-------------------|-------|
| `final` (campos) | `@dataclass(frozen=True)` | Inmutabilidad parcial o total |
| `Objects.requireNonNull()` | Validación en `__post_init__` | Dataclasses + validación manual |
| `Collections.unmodifiableList()` | `.copy()` en getters | Retorna copia defensiva |
| `ConcurrentHashMap` | `dict` + `threading.Lock` | Thread-safety manual |
| `BigDecimal` | `decimal.Decimal` | Aritmética de precisión |
| `LocalDateTime` | `datetime.datetime` | Fechas y horas |
| `LocalDate` | `datetime.date` | Solo fechas |
| Lombok `@Data` | `@dataclass` | Generación automática |
| Interface | `typing.Protocol` | Duck typing estructurado |
| `abstract class` | `ABC` + `@abstractmethod` | Clases abstractas |
| `enum` | `enum.Enum` | Enumeraciones |

## Mejores Prácticas de Python

### Inmutabilidad y Validación

```python
from dataclasses import dataclass

@dataclass
class Matricula:
    numero: str

    def __post_init__(self):
        if not self.numero:
            raise ValueError("El número de matrícula no puede ser nulo")
        # Más validaciones...
```

### Propiedades y Getters

```python
@property
def nombre_completo(self) -> str:
    """Retorna el nombre completo (nombre + apellido)."""
    return f"{self.nombre} {self.apellido}"
```

### Type Hints

```python
def programar_cita(
    self,
    paciente: Paciente,
    medico: Medico,
    sala: Sala,
    fecha_hora: datetime,
    costo: Decimal
) -> Cita:
    """Programa una nueva cita médica."""
    ...
```

### Protocols (Interfaces)

```python
from typing import Protocol

class CitaService(Protocol):
    """Interface que define operaciones de gestión de citas."""

    def programar_cita(...) -> Cita:
        ...
```

## Documentación

### Documentación Adicional

- **README.md**: Guía de usuario con instrucciones de ejecución y descripción del proyecto
- **Este archivo (CLAUDE.md)**: Guía técnica para desarrollo
- **Docstrings**: Todas las clases y métodos tienen documentación inline
- **Type hints**: Documentación de tipos en todas las firmas

### Archivos de Proyecto

- **requirements.txt**: Lista de dependencias (vacía, solo stdlib)
- **citas_hospital.csv**: Archivo CSV generado con datos de persistencia

## Evaluación y Pruebas

### Verificando Cumplimiento

Para verificar que el proyecto cumple todos los requerimientos:

1. **Ejecutar el programa**:
   ```bash
   python main.py
   ```
   - Debe completarse sin excepciones no manejadas
   - Debe demostrar todos los 8 casos de uso

2. **Verificar artefactos generados**:
   - Verificar que `citas_hospital.csv` se crea
   - Verificar que el formato CSV coincide con la especificación

3. **Verificar criterios de evaluación**:
   - ✅ Todas las 12 clases de entidad implementadas
   - ✅ 3 enums con método `get_descripcion()`
   - ✅ CitaService (Protocol) + CitaManager implementación
   - ✅ Todas las reglas de validación funcionando
   - ✅ Relaciones bidireccionales funcionando correctamente
   - ✅ Persistencia CSV (guardar + cargar) operacional

### Problemas Comunes a Evitar

- **Persona no abstracta**: Debe declararse con `ABC`
- **Falta de thread-safety**: Usar locks en CitaManager
- **No retornar copias**: Los métodos de consulta deben retornar `.copy()`
- **Algoritmo de disponibilidad incorrecto**: Debe usar ventana de 2 horas con cálculo correcto
- **Falta validación de especialidad**: `medico.especialidad` debe igualar `sala.departamento.especialidad`

## Diferencias de Diseño Python

### Ventajas sobre Java

1. **Dataclasses**: Eliminan boilerplate de constructores, getters, `__str__`, etc.
2. **Duck Typing**: Mayor flexibilidad sin sacrificar claridad con type hints
3. **Protocols**: Interfaces más pythónicas que Java interfaces
4. **Property decorators**: Getters/setters más limpios
5. **Context managers**: Manejo de archivos más seguro (`with` statements)
6. **List/Dict comprehensions**: Código más conciso para transformaciones

### Consideraciones

- Python no tiene `final` keyword → usar `frozen=True` en dataclasses
- Thread-safety manual → usar `threading.Lock` explícitamente
- No hay sobrecarga de métodos → usar valores por defecto o `*args, **kwargs`
- Inmutabilidad por convención → combinar `frozen=True` con `object.__setattr__`

## Comandos Útiles

```bash
# Ejecutar el sistema
python main.py

# Ejecutar con verbose output (si implementado)
python main.py --verbose

# Limpiar archivos generados
rm citas_hospital.csv  # Linux/Mac
del citas_hospital.csv  # Windows

# Verificar sintaxis Python
python -m py_compile main.py

# Type checking (requiere mypy)
# pip install mypy
# mypy python_hospital/
```

## Extensiones Futuras

### Funcionalidades Adicionales Sugeridas

1. **CLI mejorado**: Usar `argparse` para comandos interactivos
2. **Logging**: Integrar `logging` module para auditoría
3. **Tests unitarios**: Agregar `pytest` para testing completo
4. **Base de datos**: Migrar de CSV a SQLite/PostgreSQL con SQLAlchemy
5. **API REST**: Exponer servicios con FastAPI o Flask
6. **Validación avanzada**: Usar `pydantic` para validación de schemas

### Mejoras Técnicas

1. **Async/await**: Soporte asíncrono para operaciones I/O
2. **Caching**: Implementar `functools.lru_cache` para consultas frecuentes
3. **Serialización**: Usar `pickle` o `json` además de CSV
4. **Configuration**: Archivo de configuración (YAML/TOML) para parámetros del sistema

---

**Versión**: 1.0 (Python)
**Fecha**: 2025
**Autor**: Refactorización Python del sistema Java original
**Estado del Proyecto**: ✅ Todas las historias de usuario implementadas y validadas