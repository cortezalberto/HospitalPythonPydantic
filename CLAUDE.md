# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This repository contains a **Hospital Management System** implemented in **Python**.

The system follows 12 user stories, business rules, and design patterns for managing hospital operations including departments, doctors, patients, appointments, and medical records.

## Commands

### Python Implementation

**Run:**
```bash
# From python_hospital directory
cd python_hospital
python main.py

# As module from project root
python -m python_hospital.main
```

**Dependencies:**
- Python 3.8+
- **Pydantic 2.0+** (required for data validation)

**Install dependencies:**
```bash
pip install -r python_hospital/requirements.txt
```

## Architecture

### Core Domain Model

The system includes 12 classes + 3 enums:

**Hospital Management Hierarchy:**
- **Hospital**: Central entity containing departments and patients
- **Departamento**: Specialized medical departments (Cardiología, Pediatría, Traumatología)
- **Sala**: Treatment rooms/offices within departments
- **Medico**: Doctors with specializations and professional licenses (Matricula)
- **Paciente**: Patients with medical histories and contact information
- **Persona**: Abstract base class for Medico and Paciente

**Appointment System:**
- **CitaManager**: Main service implementing CitaService interface
- **Cita**: Appointment entities linking patients, doctors, rooms, schedules
- **EstadoCita**: States (PROGRAMADA, EN_CURSO, COMPLETADA, CANCELADA, NO_ASISTIO)

**Medical Records:**
- **HistoriaClinica**: Medical history tracking diagnoses, treatments, allergies
- **EspecialidadMedica**: 12 medical specializations enum
- **TipoSangre**: 8 blood type classifications enum

### Design Patterns

- **Service Pattern**: CitaService (Protocol) + CitaManager (implementation)
- **Strategy Pattern**: Enums encapsulate type-specific behavior with `get_descripcion()` method
- **Template Method**: Persona abstract class provides common structure
- **Manager Pattern**: CitaManager centralizes appointment logic with validation

### Critical Business Rules

When working with citas (appointments), CitaManager validates:
1. **FechaHora** must be in the future
2. **Costo** must be positive (> 0)
3. **Medico availability**: 2-hour minimum gap between appointments
4. **Sala availability**: 2-hour minimum gap between room usage
5. **Specialty matching**: `medico.especialidad == sala.departamento.especialidad`

### Data Management

**In-Memory Storage:**
- Triple-indexed by Paciente, Medico, and Sala for O(1) lookups
- Python: `dict` + `threading.Lock` for thread-safety

**CSV Persistence:**
- Format: `DNI_Paciente,DNI_Medico,Numero_Sala,FechaHora,Costo,Estado,Observaciones`
- Commas in observations escaped (replaced with semicolons)
- Save: `cita_manager.guardar_citas("file.csv")`
- Load: Requires entity resolution maps (pacientes, medicos, salas by DNI/numero)

## Key Implementation Details

### Entity Validation Rules

**DNI (Document ID):**
- Format: 7-8 digits only
- Regex: `^\d{7,8}$`
- Validated at entity creation (fail-fast)

**Matricula (Professional License):**
- Format: `MP-NNNNNN` where N = 4-6 digits
- Regex: `^MP-\d{4,6}$`
- Example: MP-12345, MP-123456

**HistoriaClinica (Medical History):**
- Auto-generated when Paciente is created
- Format: `HC-{DNI}-{AÑO}`
- Example: HC-12345678-2025

### Bidirectional Relationships

**Critical**: When establishing relationships, both sides must be updated:

```python
# Python
departamento.agregar_medico(medico)  # Sets medico.departamento internally
hospital.agregar_paciente(paciente)   # Sets paciente.hospital internally
```

**Important**: Medico specialty MUST match Departamento specialty before adding.

### Defensive Programming

**Collections returned as immutable:**
- Python: `.copy()` in getters

**String validation:**
- All strings validated as non-null and non-empty after `strip()`
- Performed in `__post_init__`

## Python-Specific Notes

### Pydantic Models (v2.x)

**CRITICAL**: All entity classes now use **Pydantic BaseModel** instead of dataclasses for automatic validation.

**Key Features:**
- Automatic type validation at instantiation
- Field constraints with `Field()` (min_length, gt, pattern, etc.)
- Custom validators with `@field_validator` decorator
- Model validators with `@model_validator` for cross-field validation
- Immutability with `Config.frozen = True`
- Arbitrary types allowed with `Config.arbitrary_types_allowed = True`

**Example Model:**
```python
from pydantic import BaseModel, Field, field_validator

class Matricula(BaseModel):
    numero: str = Field(..., min_length=1)

    @field_validator('numero')
    @classmethod
    def validar_formato(cls, v: str) -> str:
        if not re.match(r'^MP-\d{4,6}$', v):
            raise ValueError("Formato inválido")
        return v

    class Config:
        frozen = True  # Inmutable
```

**IMPORTANT**: Pydantic 2.x requires **keyword arguments** for instantiation:
```python
# ✅ Correct
medico = Medico(nombre="Juan", apellido="Perez", dni="12345678", ...)

# ❌ Wrong - will raise TypeError
medico = Medico("Juan", "Perez", "12345678", ...)
```

**Hashable Entities:**
- Implement custom `__hash__` and `__eq__` methods for dict keys
- Hash typically based on unique identifier (DNI for Medico/Paciente, numero for Sala)

```python
class Medico(Persona):
    matricula: Matricula
    especialidad: EspecialidadMedica
    departamento: Optional[Any] = Field(default=None, exclude=True)

    def __hash__(self) -> int:
        return hash(self.dni)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Medico):
            return False
        return self.dni == other.dni
```

### Property Decorators

```python
@property
def nombre_completo(self) -> str:
    return f"{self.nombre} {self.apellido}"
```

### Type Hints

- All functions have complete type annotations
- Use `typing.Protocol` for interfaces (CitaService)

### Threading

```python
from threading import Lock

class CitaManager:
    def __init__(self):
        self._lock = Lock()

    def programar_cita(self, ...):
        with self._lock:
            # Thread-safe operations
```

## Documentation Structure

### Main Documentation Files

**Root Level:**
- `CLAUDE.md` (this file): Developer guidance
- `citas_hospital.csv`: Generated CSV with appointment data

**Python Implementation (`python_hospital/`):**
- `README.md`: Python user guide
- `CLAUDE.md`: Python-specific development notes
- `requirements.txt`: Dependencies (pydantic>=2.0.0)
- `main.py`: Demo program showcasing all features

### Code Comments and Traceability

Code includes comments linking to user stories:
- `[HU-XX]`: References user story number (HU-01 through HU-12)
- `RN-XX.X`: References specific business rule within that story

**Example:**
```python
# [HU-07] RN-07.1: Validar fecha futura
# [HU-08] RN-08.1: Validar disponibilidad del médico
```

This provides traceability from requirements → code.

## Testing and Verification

### Running Demonstration

The implementation includes a comprehensive demo program:

```bash
python python_hospital/main.py
```

**Expected Output:**
1. [OK] Hospital initialization with 3 departments
2. [OK] Registration of 3 specialist doctors
3. [OK] Registration of 3 patients with medical histories
4. [OK] Scheduling of 3 medical appointments
5. [OK] System information display (departments, personnel, appointments)
6. [OK] CSV persistence testing (save/load)
7. [OK] Business rule validation tests (past dates, negative costs, incompatible specialties)
8. [OK] Final system statistics

### Verification Checklist

**Required Artifacts:**
- [ ] `citas_hospital.csv` created with correct format
- [ ] All 8 demo sections execute without unhandled exceptions
- [ ] CSV contains 3 appointments with correct data

**Architecture Verification:**
- [ ] 12 entity classes + 3 enums implemented
- [ ] CitaService Protocol + CitaManager implementation
- [ ] All 5 validation rules enforced
- [ ] Bidirectional relationships working
- [ ] CSV persistence (save + load) operational
- [ ] Persona is abstract class (ABC)
- [ ] Thread-safe indexing (Lock)
- [ ] Defensive copying in getters

## Common Issues to Avoid

1. **Pydantic Keyword Args**: Always use keyword arguments when instantiating Pydantic models (TypeError otherwise)
2. **Specialty Mismatch**: Always validate `medico.especialidad == departamento.especialidad` before adding
3. **Missing Validation**: FechaHora must be future, Costo must be positive
4. **2-Hour Window**: Availability algorithm must check absolute time difference ≥ 2 hours
5. **Immutability Violation**: Don't modify returned collections (use defensive copies)
6. **CSV Format**: Ensure commas in observations are escaped
7. **Hashability**: Entities used as dict keys need custom `__hash__` and `__eq__` methods

## Project Structure

```
tupadp2-main/
├── CLAUDE.md                   # This file
├── citas_hospital.csv          # Generated appointment data
│
└── python_hospital/            # Python implementation
    ├── entidades/              # 12 domain classes + 3 enums
    │   ├── __init__.py
    │   ├── tipo_sangre.py
    │   ├── especialidad_medica.py
    │   ├── estado_cita.py
    │   ├── matricula.py
    │   ├── persona.py          # Abstract base class
    │   ├── paciente.py
    │   ├── medico.py
    │   ├── historia_clinica.py
    │   ├── sala.py
    │   ├── departamento.py
    │   ├── hospital.py
    │   └── cita.py
    ├── servicio/               # Service layer
    │   ├── __init__.py
    │   ├── cita_exception.py
    │   ├── cita_service.py     # Protocol (interface)
    │   └── cita_manager.py     # Implementation
    ├── main.py                 # Demo entry point
    ├── README.md               # User guide
    ├── CLAUDE.md               # Development notes
    └── requirements.txt        # Dependencies (empty)
```

## Quick Start Guide

### For Development

1. Ensure Python 3.8+ installed
2. Navigate: `cd python_hospital`
3. Run: `python main.py`
4. Check generated `citas_hospital.csv`

### For Understanding Architecture

1. Read `python_hospital/CLAUDE.md` for detailed Python-specific notes
2. Read `python_hospital/README.md` for user documentation
3. Examine `main.py` for comprehensive usage examples
4. Review entity classes in `entidades/` for domain model details

## Notes for Future Development

- Implementation is feature-complete for the 12 user stories
- **Now uses Pydantic 2.x** for data validation (refactored from dataclasses)
- Thread-safety is implemented but not extensively tested under load
- System is designed for in-memory operation with optional CSV persistence

### Potential Extensions

1. **CLI mejorado**: Use `argparse` for interactive commands
2. **Logging**: Integrate `logging` module for audit trail
3. **Unit Tests**: Add `pytest` for comprehensive testing
4. **Database**: Migrate from CSV to SQLite/PostgreSQL with SQLAlchemy
5. **REST API**: Expose services with FastAPI or Flask (Pydantic already integrated)
6. **Async Support**: Add `asyncio` for I/O operations
7. **Caching**: Implement `functools.lru_cache` for frequent queries