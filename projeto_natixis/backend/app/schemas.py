from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


# ---------- Auth ----------

class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    is_admin: bool


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_user: int
    username: str
    is_admin: bool
    created_at: datetime


# ---------- Colaborador ----------

class ColaboradorBase(BaseModel):
    nome: str
    funcao: str
    ativo: bool = True


class ColaboradorOut(ColaboradorBase):
    model_config = ConfigDict(from_attributes=True)
    id_colaborador: int
    id_pedido: int


# ---------- Pedido Onboarding (Create Process panel) ----------

class PedidoCreateRequest(BaseModel):
    nome: str
    funcao: str
    prioridade: str = "normal"
    data_entrada: Optional[date] = None


class PedidoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_pedido: int
    data_entrada: date
    estado_processo: str
    prioridade: str


class PedidoDetailOut(PedidoOut):
    colaborador: Optional[ColaboradorOut] = None
    materiais: List["MaterialSoftwareOut"] = []
    contas: List["ContaSistemaOut"] = []


# ---------- Material / Software (Inserting Data panel) ----------

class MaterialSoftwareCreate(BaseModel):
    id_pedido: int
    categoria: str
    descricao: str
    estado_stock: str = "pending"


class MaterialSoftwareOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_serie: int
    categoria: str
    descricao: str
    estado_stock: str
    id_pedido: int


class MaterialSoftwareStatusUpdate(BaseModel):
    estado_stock: str


# ---------- Conta Sistema ----------

class ContaSistemaCreate(BaseModel):
    id_pedido: int
    plataforma: str
    username: str
    data_criacao: Optional[date] = None


class ContaSistemaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_conta: int
    plataforma: str
    username: str
    data_criacao: Optional[date]
    id_pedido: int


# ---------- Process status update (Process Admin panel) ----------

class PedidoStatusUpdate(BaseModel):
    estado_processo: str


PedidoDetailOut.model_rebuild()
