from sqlalchemy import (
    Column, Integer, String, Boolean, Date, DateTime,
    ForeignKey, Text, func
)
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id_user = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    is_admin = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, server_default=func.now())


class PedidoOnboarding(Base):
    __tablename__ = "pedido_onboarding"

    id_pedido = Column(Integer, primary_key=True, index=True)
    data_entrada = Column(Date, server_default=func.current_date())
    estado_processo = Column(String(50), nullable=False, default="pending")
    prioridade = Column(String(20), nullable=False, default="normal")

    colaborador = relationship(
        "Colaborador", back_populates="pedido", uselist=False, cascade="all, delete-orphan"
    )
    materiais = relationship(
        "MaterialSoftware", back_populates="pedido", cascade="all, delete-orphan"
    )
    contas = relationship(
        "ContaSistema", back_populates="pedido", cascade="all, delete-orphan"
    )


class Colaborador(Base):
    __tablename__ = "colaborador"

    id_colaborador = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    funcao = Column(String(100), nullable=False)
    ativo = Column(Boolean, nullable=False, default=True)
    id_pedido = Column(
        Integer, ForeignKey("pedido_onboarding.id_pedido", ondelete="CASCADE"),
        nullable=False, unique=True
    )

    pedido = relationship("PedidoOnboarding", back_populates="colaborador")


class MaterialSoftware(Base):
    __tablename__ = "material_software"

    id_serie = Column(Integer, primary_key=True, index=True)
    categoria = Column(String(100), nullable=False)
    descricao = Column(Text, nullable=False)
    estado_stock = Column(String(50), nullable=False, default="pending")
    id_pedido = Column(
        Integer, ForeignKey("pedido_onboarding.id_pedido", ondelete="CASCADE"),
        nullable=False
    )

    pedido = relationship("PedidoOnboarding", back_populates="materiais")


class ContaSistema(Base):
    __tablename__ = "conta_sistema"

    id_conta = Column(Integer, primary_key=True, index=True)
    plataforma = Column(String(100), nullable=False)
    username = Column(String(150), nullable=False)
    data_criacao = Column(Date)
    id_pedido = Column(
        Integer, ForeignKey("pedido_onboarding.id_pedido", ondelete="CASCADE"),
        nullable=False
    )

    pedido = relationship("PedidoOnboarding", back_populates="contas")
