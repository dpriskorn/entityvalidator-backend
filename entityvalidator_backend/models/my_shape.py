from typing import Any

from src.shape import Shape


class MyShape(Shape):
    """We overload methods to make it work for any Wikibase
    schema = EntitySchema ID"""

    entity_schema_data: dict[str, Any]

    def __init__(self, schema: str, entity_schema_data: dict[str, Any]) -> None:
        self._json_text = entity_schema_data
        super().__init__(schema, "")

    def _get_schema_json(self, schema) -> None:
        """Disable downloading"""
