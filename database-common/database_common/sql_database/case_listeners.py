from typing import Any, Type, Union

from sqlalchemy import event
from sqlalchemy.engine import Connection
from sqlalchemy.orm import InstanceState, Mapper


def to_lower_case(value: Any) -> Union[str, Any]:
    if isinstance(value, str):
        return value.lower()
    return value


def to_pascal_case(value: Any) -> Union[str, Any]:
    if isinstance(value, str):
        return "".join(word.capitalize() for word in value.split("_"))
    return value


# ORM event listener for converting fields to lower case
def add_case_listener(cls: Type[Any], *fields: str) -> None:
    @event.listens_for(cls, "before_insert")
    @event.listens_for(cls, "before_update")
    def before_insert_update(
        mapper: Mapper[Any], connection: Connection, target: Any
    ) -> None:  # type: ignore
        for field in fields:
            value = getattr(target, field)
            setattr(target, field, to_lower_case(value))

    @event.listens_for(cls, "load")
    def receive_load(target: Any, context: InstanceState[Any]) -> None:  # type: ignore
        for field in fields:
            value = getattr(target, field)
            setattr(target, field, to_pascal_case(value))
