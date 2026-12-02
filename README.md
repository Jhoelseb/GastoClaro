# GastoClaro

Sistema de gestión de gastos personales desarrollado con Python, FastAPI, SQLite y Clean Architecture.

## 1. Descripción

GastoClaro permite registrar y consultar gastos personales, establecer presupuestos mensuales por categoría y analizar el comportamiento financiero mediante resúmenes mensuales y un dashboard web.

## 2. Funcionalidades

- Registro de gastos personales.
- Consulta de gastos por rango de fechas.
- Filtrado de gastos por categoría.
- Creación y consulta de presupuestos mensuales.
- Generación de resúmenes financieros mensuales.
- Cálculo de gastos, presupuesto disponible y porcentaje de utilización.
- Identificación de presupuestos excedidos.
- Respuestas de API en formato JSON o texto.
- Persistencia de información mediante SQLite.
- Dashboard web para visualizar la información financiera.

## 3. Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python 3.12+ | Lenguaje de programación |
| FastAPI | Desarrollo de API REST |
| SQLite | Base de datos |
| Pydantic | Validación de datos |
| Uvicorn | Servidor ASGI |
| Pytest | Pruebas automatizadas |
| Ruff | Calidad y formato del código |
| Import Linter | Verificación arquitectónica |

## 4. Arquitectura del proyecto

El proyecto utiliza Clean Architecture para separar las reglas de negocio de los detalles de implementación.

### Capas

- Domain: entidades, reglas y lógica central del negocio.
- Application: casos de uso, DTO y puertos.
- Adapters: controladores, presentadores y adaptadores de repositorios.
- Infrastructure: base de datos, API web, rutas y archivos estáticos.

La dirección de dependencias es:

Infrastructure → Adapters → Application → Domain.

### Estructura general

```text
GastoClaro/
├── docs/
├── src/
│   └── gastoclaro/
│       ├── domain/
│       ├── application/
│       │   ├── dtos/
│       │   ├── ports/
│       │   └── use_cases/
│       ├── adapters/
│       │   ├── controllers/
│       │   ├── presenters/
│       │   └── repositories/
│       └── infrastructure/
│           ├── database/
│           └── web/
│               ├── routes/
│               └── static/
├── tests/
│   ├── unit/
│   └── integration/
├── pyproject.toml
└── README.md
```

## 5. Instalación

Se requiere Python 3.12 o superior.

Crear entorno virtual:

```powershell
py -3.12 -m venv .venv
```

Activar entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## 6. Ejecución

Iniciar el servidor:

```powershell
python -m uvicorn gastoclaro.infrastructure.web.main:app --reload
```

Direcciones disponibles:

- Dashboard: http://127.0.0.1:8000/
- Documentación Swagger: http://127.0.0.1:8000/docs
- Verificación del sistema: http://127.0.0.1:8000/api/health

La base de datos SQLite utiliza por defecto la ruta `data/gastoclaro.db`.

## 7. Endpoints de la API

### Gastos

| Método | Endpoint | Descripción |
|---|---|---|
| POST | /api/expenses | Registrar un gasto |
| GET | /api/expenses | Consultar gastos por fechas y categoría |

### Presupuestos

| Método | Endpoint | Descripción |
|---|---|---|
| POST | /api/budgets | Guardar un presupuesto |
| GET | /api/budgets/{category} | Consultar presupuesto por categoría |

### Resumen

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /api/summary/monthly | Obtener resumen financiero mensual |

### Sistema

| Método | Endpoint | Descripción |
|---|---|---|
| GET | /api/health | Verificar disponibilidad del sistema |

Las rutas de gastos, presupuestos y resumen admiten el parámetro `output_format=json` o `output_format=text`.

## 8. Ejemplos de solicitudes

### Registrar gasto

POST /api/expenses

```json
{
  "amount": "25.00",
  "category": "Alimentación",
  "expense_date": "2026-12-01",
  "description": "Compra de alimentos"
}
```

### Registrar presupuesto

POST /api/budgets

```json
{
  "category": "Alimentación",
  "monthly_amount": "1000.00"
}
```

### Consultar gastos

GET /api/expenses?start_date=2026-12-01&end_date=2026-12-31

### Consultar resumen mensual

GET /api/summary/monthly?year=2026&month=12

## 9. Pruebas y calidad

Ejecutar pruebas automatizadas:

```powershell
python -m pytest -v
```

Verificar calidad del código:

```powershell
ruff check src tests
```

Verificar formato:

```powershell
ruff format --check src tests
```

Verificar dependencias arquitectónicas:

```powershell
lint-imports
```

La última ejecución registrada del proyecto obtuvo:

- 46 pruebas aprobadas.
- 0 errores de Ruff.
- 2 contratos arquitectónicos aprobados.

## 10. Objetivo del proyecto

Desarrollar una aplicación de gestión financiera personal que permita controlar los gastos, establecer límites presupuestarios y facilitar la toma de decisiones mediante información organizada y visual.

---

**GastoClaro – Finanzas personales bajo control.**
