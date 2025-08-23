from typing import Any

from src.comparejsonld import CompareJSONLD  # type:ignore


class MyCompareJSONLD(CompareJSONLD):
    """This disables downloading to speed up validation"""

    entity_data: dict[str, Any]

    def __init__(self, shape: dict, entity: str, entity_data: dict[str, Any]) -> None:
        self._entities = entity_data
        super().__init__(shape, entity, "")

    def _get_entity_json(self) -> None:
        """Disable downloading"""

    def _get_property_names(self, language: str) -> None:
        """Disable downloading"""
        self._names: dict = {}
        wikidata_property_list: list = [
            self._props[i * 49 : (i + 1) * 49]
            for i in range((len(self._props) + 48) // 48)
        ]
        for element in wikidata_property_list:
            # print(element)
            for item in element:
                self._names[item] = ""
            # print(self._names)
