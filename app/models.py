from datetime import datetime
from typing import List

from pydantic import BaseModel, Field, model_validator


class Origin(BaseModel):
    x: float
    y: float
    yaw: float


class MapCreate(BaseModel):
    name: str = Field(min_length=1)
    source: str = Field(min_length=1)      # "odometry_baseline" oder "slam_toolbox", ...
    frame: str = Field(min_length=1)       # "map", ...
    resolution: float = Field(gt=0)        # Zellgroesse in Meter pro Zelle
    width: int = Field(gt=0)               # Anzahl Zellen in x-Richtung
    height: int = Field(gt=0)              # Anzahl Zellen in y-Richtung
    origin: Origin
    data: List[int]                        # Rasterdaten wie bei OccupancyGrid: -1 = unbekannt, 0 = frei, 100 = belegt

    @model_validator(mode="after")
    def check_data(self):
        if len(self.data) != self.width * self.height:
            raise ValueError("data Wert muss width * height sein")

        for value in self.data:
            if value < -1 or value > 100:
                raise ValueError("data Wert muss zwischen -1 und 100 liegen")

        return self


class MapSummary(BaseModel):
    id: int
    name: str
    created_at: datetime
    source: str
    frame: str
    resolution: float
    width: int
    height: int
    origin: Origin


class MapDetail(MapSummary):
    data: List[int]
