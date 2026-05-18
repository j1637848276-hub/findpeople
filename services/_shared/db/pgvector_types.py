from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from sqlalchemy.types import UserDefinedType


class Vector(UserDefinedType[list[float]]):
    cache_ok = True

    def __init__(self, dimension: int) -> None:
        if dimension <= 0:
            raise ValueError("vector dimension must be a positive integer")
        self.dimension = dimension

    def get_col_spec(self, **kw: Any) -> str:
        return f"vector({self.dimension})"

    def bind_processor(self, dialect: Any) -> Callable[[Sequence[float] | None], str | None]:
        def process(value: Sequence[float] | None) -> str | None:
            if value is None:
                return None
            values = [float(item) for item in value]
            if len(values) != self.dimension:
                raise ValueError(f"expected vector dimension {self.dimension}, got {len(values)}")
            return "[" + ",".join(str(item) for item in values) + "]"

        return process
