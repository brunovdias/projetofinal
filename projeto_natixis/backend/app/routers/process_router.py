from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(tags=["process"])


# ---------- Create Process panel ----------

@router.post("/processes", response_model=schemas.PedidoDetailOut)
def create_process(
    payload: schemas.PedidoCreateRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    pedido = models.PedidoOnboarding(
        data_entrada=payload.data_entrada,
        estado_processo="initialization",
        prioridade=payload.prioridade,
    )
    db.add(pedido)
    db.flush()  # get id_pedido before commit

    colaborador = models.Colaborador(
        nome=payload.nome,
        funcao=payload.funcao,
        ativo=True,
        id_pedido=pedido.id_pedido,
    )
    db.add(colaborador)
    db.commit()
    db.refresh(pedido)
    return pedido


@router.get("/processes", response_model=List[schemas.PedidoDetailOut])
def list_processes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.PedidoOnboarding)
        .options(
            joinedload(models.PedidoOnboarding.colaborador),
            joinedload(models.PedidoOnboarding.materiais),
            joinedload(models.PedidoOnboarding.contas),
        )
        .all()
    )


@router.get("/processes/{id_pedido}", response_model=schemas.PedidoDetailOut)
def get_process(
    id_pedido: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    pedido = (
        db.query(models.PedidoOnboarding)
        .options(
            joinedload(models.PedidoOnboarding.colaborador),
            joinedload(models.PedidoOnboarding.materiais),
            joinedload(models.PedidoOnboarding.contas),
        )
        .filter(models.PedidoOnboarding.id_pedido == id_pedido)
        .first()
    )
    if not pedido:
        raise HTTPException(status_code=404, detail="Process not found")
    return pedido


# ---------- Inserting Data panel (hardware/software) ----------

@router.post("/materials", response_model=schemas.MaterialSoftwareOut)
def insert_material(
    payload: schemas.MaterialSoftwareCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    pedido = db.query(models.PedidoOnboarding).filter(
        models.PedidoOnboarding.id_pedido == payload.id_pedido
    ).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Process not found")

    material = models.MaterialSoftware(**payload.model_dump())
    db.add(material)
    db.commit()
    db.refresh(material)
    return material


@router.patch("/materials/{id_serie}", response_model=schemas.MaterialSoftwareOut)
def update_material_status(
    id_serie: int,
    payload: schemas.MaterialSoftwareStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    material = db.query(models.MaterialSoftware).filter(
        models.MaterialSoftware.id_serie == id_serie
    ).first()
    if not material:
        raise HTTPException(status_code=404, detail="Material/software entry not found")

    material.estado_stock = payload.estado_stock
    db.commit()
    db.refresh(material)
    return material


# ---------- System accounts (VPN / Email / Microsoft Account, etc.) ----------

@router.post("/accounts", response_model=schemas.ContaSistemaOut)
def insert_account(
    payload: schemas.ContaSistemaCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    pedido = db.query(models.PedidoOnboarding).filter(
        models.PedidoOnboarding.id_pedido == payload.id_pedido
    ).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Process not found")

    conta = models.ContaSistema(**payload.model_dump())
    db.add(conta)
    db.commit()
    db.refresh(conta)
    return conta
