from typing import Generic, Optional, Type, TypeVar, Any, Union

import sqlalchemy
from api_common.api.exceptions import (
    ObjectNotFoundException,
    UniqueKeyViolationException,
)
from pydantic import BaseModel
from sqlalchemy.orm import contains_eager

ModelType = TypeVar("ModelType", bound=Any)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: Type[ModelType], db_object):
        self.model = model
        self.db_object = db_object

    # TODO: Add option of filtering by is_deleted
    def get(self, id: Union[int, str]) -> Optional[ModelType]:
        obj: Optional[ModelType] = (
            self.db_object.db.query(self.model).filter(self.model.id == id).first()
        )
        if obj is None:
            raise ObjectNotFoundException(status_code=404, detail="Not Found")
        return obj

    def list(
        self,
        filter: list[tuple] = None,
        joins: list[str] = None,
        distinct_on: str = None,
    ) -> list[ModelType]:
        """
        Retrieves a list of model instances based on specified filters and join conditions.

        This method constructs a query to fetch instances of the model associated with
        this service. It supports filtering, joining related models, and ensuring
        distinct results.

        Args:
            filter (list[tuple], optional): A list of filter conditions to apply to the query.
                Each tuple in the list should be a valid SQLAlchemy filter condition.
                Defaults to None.
            joins (list[str], optional): A list of attribute names to join with the main model.
                Each string should correspond to a relationship defined on the model.
                Defaults to None.
            distinct_on (str, optional): The name of the attribute to use for ensuring
                distinct results. If provided, the query will return only distinct
                values for this attribute. Defaults to None.

        Returns:
            list[ModelType]: A list of model instances that match the specified criteria.
                ModelType is the type of the model associated with this service.

        Raises:
            AttributeError: If a join is specified for an attribute that doesn't exist
                on the model.
            SQLAlchemyError: If there's an issue executing the sql_database query.

        Example:
            # Assuming 'user_service' is an instance of a service using this method
            litellm_openlit = user_service.list(
                filter=[(User.age > 18), (User.is_active == True)],
                joins=['posts'],
                distinct_on='id'
            )
            # This will return all active litellm_openlit over 18, including their posts,
            # ensuring each user appears only once in the result.

        Note:
            - The method uses eager loading for joins to optimize sql_database queries.
            - Filters are combined using AND logic.
            - The distinct operation, if used, may impact query performance on large datasets.
        """
        query = self.db_object.db.query(self.model)
        if joins:
            for join in joins:
                query = query.join(getattr(self.model, join)).options(
                    contains_eager(getattr(self.model, join))
                )
        if filter is not None:
            query = query.filter(sqlalchemy.and_(*filter))
        if distinct_on:
            query = query.distinct(getattr(self.model, distinct_on))
        objs: list[ModelType] = query.all()
        return objs

    def create(self, obj: CreateSchemaType) -> ModelType:
        db_obj: ModelType = self.model(**obj.model_dump())
        self.db_object.db.add(db_obj)
        try:
            self.db_object.db.commit()
        except sqlalchemy.exc.IntegrityError as e:
            self.db_object.db.rollback()
            if "duplicate" in str(e).lower():
                raise UniqueKeyViolationException(
                    status_code=409, detail="Conflict Error"
                ) from e
            else:
                raise e
        return db_obj

    def update(self, id: Union[int, str], obj: UpdateSchemaType) -> Optional[ModelType]:
        db_obj = self.get(id)
        for column, value in obj.model_dump(exclude_unset=True).items():
            setattr(db_obj, column, value)
        try:
            self.db_object.db.commit()
        except sqlalchemy.exc.IntegrityError as e:
            self.db_object.db.rollback()
            if "duplicate" in str(e).lower():
                raise UniqueKeyViolationException(
                    status_code=409, detail="Conflict Error"
                ) from e
            else:
                raise e
        return db_obj

    def delete(self, id: Union[int, str], hard_delete: bool = False) -> None:
        db_obj = self.get(id)
        if hard_delete:
            self.db_object.db.delete(db_obj)
        else:
            db_obj.is_deleted = True
            self.db_object.db.add(db_obj)
        try:
            self.db_object.db.commit()
        except sqlalchemy.exc.IntegrityError as e:
            self.db_object.db.rollback()
            if "duplicate key" in str(e):
                raise UniqueKeyViolationException(
                    status_code=409, detail="Conflict Error"
                ) from e
            else:
                raise e
