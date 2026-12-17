from typing import List

from fastapi import APIRouter, Depends, HTTPException, status

from .. import database
from ..models import MapCreate, MapDetail, MapSummary
from ..security import check_api_key

router = APIRouter(prefix="/maps", tags=["maps"])


@router.post("", response_model=MapDetail, status_code=status.HTTP_201_CREATED, dependencies=[Depends(check_api_key)])
def create_map(new_map: MapCreate):
    return database.insert_map(new_map)


@router.get("", response_model=List[MapSummary])
def list_maps():
    return database.list_maps()


@router.get("/{map_id}", response_model=MapDetail)
def get_map(map_id: int):
    found = database.get_map(map_id)
    if found is None:
        raise HTTPException(status_code=404, detail="Karte nicht gefunden")
    return found


@router.delete("/{map_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(check_api_key)])
def delete_map(map_id: int):
    deleted = database.delete_map(map_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Karte nicht gefunden")