from pydantic import BaseModel

from entityvalidator_backend.enums import Necessity, PropertyResponse


class PropertyValue(BaseModel):
    name: str = ""
    necessity: Necessity
    response: PropertyResponse | None = None
