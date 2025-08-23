import logging
import re
from re import Pattern
from typing import Any

from pydantic import BaseModel

import config
from entityvalidator_backend.exceptions import EntityIdError
from entityvalidator_backend.models.my_compare_jsonld import MyCompareJSONLD
from entityvalidator_backend.models.my_shape import MyShape
from entityvalidator_backend.models.result import Result

logger = logging.getLogger(__name__)


class Entity(BaseModel):
    """Orchestrate downloading and validation"""

    entity_id: str
    entity_id_regex: Pattern = re.compile(r"[QL]\d+")
    entity_data: dict[str, Any]
    entity_schema_data: dict[str, Any]
    eid: str  # entityshape
    result: Result = Result()
    compare_shape_result: dict[str, Any] = {}
    wikibase_url: str = "http://www.wikidata.org"
    mediawiki_api_url: str = "https://www.wikidata.org/w/api.php"
    user_agent: str = config.user_agent

    def __check_inputs__(self):
        if not re.match(self.entity_id_regex, self.entity_id):
            raise EntityIdError(
                "The entity id has to be Q or L followed by only numbers like this: Q100"
            )

    def __validate__(self):
        logger.debug("__validate__: running")

        # start_shape = time.time()
        shape: MyShape = MyShape(
            schema=self.eid,
            entity_schema_data=self.entity_schema_data,
        )
        # shape_time = time.time() - start_shape
        # print(f"MyShape creation took {shape_time:.2f} seconds")

        # start_compare = time.time()
        comparison: MyCompareJSONLD = MyCompareJSONLD(
            shape=shape.get_json_ld(),
            entity=self.entity_id,
            entity_data=self.entity_data,
        )
        # compare_time = time.time() - start_compare
        # print(f"MyCompareJSONLD creation took {compare_time:.2f} seconds")

        self.compare_shape_result = {
            "general": comparison.get_general(),
            "properties": comparison.get_properties(),
            "statements": comparison.get_statements(),
        }

    def __parse_result__(self) -> None:
        logger.debug("__parse_result__: running")
        if self.compare_shape_result:
            self.result = Result(**self.compare_shape_result)
            self.result.analyze()
        else:
            print("No compare shape result")

    def check_and_validate(self) -> None:
        """This method checks if we got the 3 parameters we need and
        gets the results and return them"""
        self.__check_inputs__()
        self.__validate__()
        self.__parse_result__()

    def to_dict(self) -> dict[Any, Any]:
        json_ = self.result.to_dict()
        json_["entity"] = self.entity_id
        return json_
