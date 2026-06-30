from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/processes", response_model=List[schemas.PedidoDetailOut])
def list_all_processes(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin),
):
    """Full admin view of every onboarding process, with collaborator,
    hardware/software allocations, and system accounts — matches the
    Process_admin / Process_status mockup panels."""
    return (
        db.query(models.PedidoOnboarding)
        .options(
            joinedload(models.PedidoOnboarding.colaborador),
            joinedload(models.PedidoOnboarding.materiais),
            joinedload(models.PedidoOnboarding.contas),
        )
        .all()
    )


@router.patch("/processes/{id_pedido}/status", response_model=schemas.PedidoOut)
def update_process_status(
    id_pedido: int,
    payload: schemas.PedidoStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_admin),
):
    pedido = db.query(models.PedidoOnboarding).filter(
        models.PedidoOnboarding.id_pedido == id_pedido
    ).first()
    if not pedido:
        raise HTTPException(status_code=404, detail="Process not found")

    pedido.estado_processo = payload.estado_processo
    db.commit()
    db.refresh(pedido)
    return pedido
