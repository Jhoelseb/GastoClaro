import json
from dataclasses import fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum


class OutputPresenter:
    """Formats application DTOs as readable text or JSON."""

    def present(self, data, output_format: str = "text") -> str:
        selected_format = output_format.strip().lower()
        payload = self._serialize(data)

        if selected_format == "json":
            return json.dumps(
                payload,
                ensure_ascii=False,
                indent=2,
            )

        if selected_format == "text":
            return self._format_text(payload)

        raise ValueError("Formato no válido. Utilice 'text' o 'json'.")

    def to_text(self, data) -> str:
        return self.present(data, "text")

    def to_json(self, data) -> str:
        return self.present(data, "json")

    def _serialize(self, value):
        if isinstance(value, Enum):
            return value.value

        if isinstance(value, (datetime, date)):
            return value.isoformat()

        if isinstance(value, Decimal):
            return str(value)

        if is_dataclass(value) and not isinstance(value, type):
            return {
                item.name: self._serialize(getattr(value, item.name))
                for item in fields(value)
            }

        if isinstance(value, dict):
            return {key: self._serialize(item) for key, item in value.items()}

        if isinstance(value, (list, tuple)):
            return [self._serialize(item) for item in value]

        return value

    def _currency(self, value) -> str:
        if value is None:
            return "Sin presupuesto"

        return f"Bs {value}"

    def _format_text(self, data) -> str:
        if isinstance(data, list):
            if not data:
                return "No hay registros disponibles."

            results = [
                f"{index}. {self._format_text(item)}"
                for index, item in enumerate(data, start=1)
            ]

            return "\n\n".join(results)

        if not isinstance(data, dict):
            return str(data)

        # Resumen mensual
        if {"year", "month", "categories"} <= data.keys():
            lines = [f"RESUMEN MENSUAL: {data['month']:02d}/{data['year']}"]

            for item in data["categories"]:
                usage = item["usage_percentage"]

                usage_text = "No disponible" if usage is None else f"{usage}%"

                lines.extend(
                    [
                        "",
                        f"Categoría: {item['category']}",
                        f"Total gastado: {self._currency(item['total_spent'])}",
                        f"Presupuesto: {self._currency(item['budget_amount'])}",
                        f"Restante: {self._currency(item['remaining'])}",
                        f"Uso: {usage_text}",
                        f"Estado: {item['status']}",
                    ]
                )

            return "\n".join(lines)

        # Gasto registrado
        if {"amount", "expense_date", "description"} <= data.keys():
            lines = [
                "GASTO REGISTRADO",
                f"Descripción: {data['description']}",
                f"Monto: {self._currency(data['amount'])}",
                f"Categoría: {data['category']}",
                f"Fecha: {data['expense_date']}",
            ]

            if data.get("alert"):
                lines.append(f"Alerta: {data['alert']}")

            return "\n".join(lines)

        # Presupuesto registrado
        if {"monthly_amount", "category"} <= data.keys():
            return "\n".join(
                [
                    "PRESUPUESTO GUARDADO",
                    f"Categoría: {data['category']}",
                    f"Presupuesto mensual: {self._currency(data['monthly_amount'])}",
                ]
            )

        return "\n".join(f"{key}: {value}" for key, value in data.items())
