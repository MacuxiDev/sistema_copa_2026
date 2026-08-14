# routers/partidas.py
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import crud, schemas, auth
from database import get_db

router = APIRouter(
    prefix="/partidas",
    tags=["Partidas"],
)

# --- Endpoints de Admin ---

@router.post("/", response_model=schemas.Partida)
def create_partida(
    partida: schemas.PartidaCreate,
    db: Session = Depends(get_db),
    current_admin: schemas.Usuario = Depends(auth.get_current_admin_user),
):
    return crud.create_partida(db=db, partida=partida)

@router.patch("/{id_partida}/iniciar", response_model=schemas.Partida)
def iniciar_partida(
    id_partida: int,
    db: Session = Depends(get_db),
    current_admin: schemas.Usuario = Depends(auth.get_current_admin_user),
):
    db_partida = crud.get_partida(db, id_partida)
    if not db_partida:
        raise HTTPException(status_code=404, detail="Partida não encontrada.")
    if db_partida.status != schemas.StatusPartidaEnum.agendada:
        raise HTTPException(
            status_code=400,
            detail="Só é possível iniciar partidas com status 'agendada'."
        )
    return crud.update_partida_status(db, id_partida, schemas.StatusPartidaEnum.em_andamento)

@router.patch("/{id_partida}/liquidar", response_model=schemas.Partida)
def liquidar_partida(
    id_partida: int,
    dados: schemas.PartidaLiquidar,
    db: Session = Depends(get_db),
    current_admin: schemas.Usuario = Depends(auth.get_current_admin_user),
):
    resultado = crud.liquidar_partida(db, id_partida, dados.gols_a, dados.gols_b)
    if isinstance(resultado, dict) and "erro" in resultado:
        raise HTTPException(status_code=400, detail=resultado["erro"])
    return resultado

@router.patch("/{id_partida}/cancelar", response_model=schemas.Partida)
def cancelar_partida(
    id_partida: int,
    dados: schemas.PartidaCancelar,
    db: Session = Depends(get_db),
    current_admin: schemas.Usuario = Depends(auth.get_current_admin_user),
):
    resultado = crud.cancelar_partida(db, id_partida, dados.motivo)
    if isinstance(resultado, dict) and "erro" in resultado:
        raise HTTPException(status_code=400, detail=resultado["erro"])
    return resultado

# --- Endpoints de Usuário Comum ---

@router.get("/agendadas", response_model=List[schemas.Partida])
def listar_partidas_agendadas(
    skip: int = 0,
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: schemas.Usuario = Depends(auth.get_current_active_user),
):
    return crud.get_partidas_agendadas(db, id_usuario=current_user.id_usuario, skip=skip, limit=limit)

@router.get("/{id_partida}", response_model=schemas.Partida)
def read_partida(
    id_partida: int,
    db: Session = Depends(get_db),
    current_user: schemas.Usuario = Depends(auth.get_current_active_user),
):
    db_partida = crud.get_partida(db, id_partida)
    if not db_partida:
        raise HTTPException(status_code=404, detail="Partida não encontrada.")
    return db_partida