# Integración del dashboard GastoClaro

## 1. Copiar los archivos estáticos

Extrae el ZIP en la raíz de tu proyecto `GastoClaro`, conservando las carpetas. Deben quedar:

```text
src/gastoclaro/infrastructure/web/static/
├── index.html
├── styles.css
└── app.js
```

## 2. Modificar `src/gastoclaro/infrastructure/web/app.py`

Añade estos imports junto a los imports de FastAPI:

```python
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
```

Dentro de `create_app`, inmediatamente después de crear `application = FastAPI(...)`, añade:

```python
static_directory = Path(__file__).parent / "static"
application.mount(
    "/static",
    StaticFiles(directory=static_directory),
    name="static",
)
```

Al final de `create_app`, reemplaza la ruta actual `@application.get("/")` que devuelve el JSON de bienvenida por:

```python
    @application.get("/", tags=["Interfaz"], include_in_schema=False)
    def dashboard():
        return FileResponse(static_directory / "index.html")
```

Si deseas conservar el mensaje JSON de la API, puedes publicarlo en `/api`:

```python
    @application.get("/api", tags=["Sistema"])
    def api_root():
        return {
            "application": "GastoClaro",
            "message": "API funcionando correctamente.",
            "documentation": "/docs",
        }
```

No elimines los routers existentes ni cambies los controladores, casos de uso o repositorios.

## 3. Ejecutar y comprobar

Desde la raíz del proyecto, con el entorno virtual activo:

```powershell
ruff format src/gastoclaro/infrastructure/web
ruff check src tests
python -m pytest -v
python -m uvicorn gastoclaro.infrastructure.web.main:app --reload
```

Abre:

- `http://127.0.0.1:8000/` — dashboard.
- `http://127.0.0.1:8000/docs` — documentación Swagger.
- `http://127.0.0.1:8000/api/health` — estado de la API.

## 4. Endpoints que utiliza el dashboard

- `GET /api/summary/monthly?year=AAAA&month=MM`
- `GET /api/expenses?start_date=AAAA-MM-DD&end_date=AAAA-MM-DD`
- `POST /api/expenses`
- `POST /api/budgets`

El dashboard utiliza los nombres de campos que ya existen en tus esquemas: `amount`, `category`, `expense_date`, `description` y `monthly_amount`.

**Límite de la API actual:** no hay endpoints para editar o eliminar gastos, por lo que esta primera interfaz permite registrar y consultar gastos, además de crear o actualizar presupuestos. No muestra botones ficticios para operaciones que el backend todavía no soporta.

La hoja de estilos usa Google Fonts como mejora progresiva; si no hay conexión a Internet, se aplicarán las fuentes de respaldo del sistema.
