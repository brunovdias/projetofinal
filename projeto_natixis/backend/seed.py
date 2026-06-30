"""
Populates the database with sample data for development/testing.

Run inside the backend container:
    docker compose exec backend python seed.py

Safe to re-run: it clears existing rows in these tables first.
"""

from datetime import date, timedelta

from app.database import SessionLocal
from app import models
from app.auth import hash_password


def run():
    db = SessionLocal()
    try:
        # Clear existing data (children first, due to FKs)
        db.query(models.ContaSistema).delete()
        db.query(models.MaterialSoftware).delete()
        db.query(models.Colaborador).delete()
        db.query(models.PedidoOnboarding).delete()
        db.query(models.User).delete()
        db.commit()

        # ---------- Users ----------
        users = [
            models.User(username="admin", password_hash=hash_password("admin123"), is_admin=True),
            models.User(username="hr_user", password_hash=hash_password("hr12345"), is_admin=False),
        ]
        db.add_all(users)
        db.commit()

        # ---------- Onboarding processes ----------
        pedidos_data = [
            {
                "nome": "Maria Silva",
                "funcao": "Software Engineer",
                "prioridade": "high",
                "estado_processo": "accounts_created",
                "dias_atras": 5,
                "materiais": [
                    ("hardware", "Laptop - Dell Latitude 7440", "completed"),
                    ("software", "JetBrains IntelliJ License", "completed"),
                    ("hardware", "Monitor - Dell 27\" UltraSharp", "ongoing"),
                ],
                "contas": [
                    ("VPN", "msilva.vpn"),
                    ("EMAIL", "maria.silva@company.com"),
                    ("Microsoft Account", "msilva@company.onmicrosoft.com"),
                ],
            },
            {
                "nome": "Joao Pereira",
                "funcao": "Data Analyst",
                "prioridade": "normal",
                "estado_processo": "initialization",
                "dias_atras": 1,
                "materiais": [
                    ("hardware", "Laptop - Lenovo ThinkPad X1", "pending"),
                    ("software", "Microsoft Office 365", "pending"),
                ],
                "contas": [
                    ("EMAIL", "joao.pereira@company.com"),
                ],
            },
            {
                "nome": "Ana Costa",
                "funcao": "Product Manager",
                "prioridade": "high",
                "estado_processo": "completed",
                "dias_atras": 14,
                "materiais": [
                    ("hardware", "Laptop - MacBook Pro 14\"", "completed"),
                    ("hardware", "Phone - iPhone 14", "completed"),
                    ("software", "Figma License", "completed"),
                ],
                "contas": [
                    ("VPN", "acosta.vpn"),
                    ("EMAIL", "ana.costa@company.com"),
                    ("Microsoft Account", "acosta@company.onmicrosoft.com"),
                ],
            },
            {
                "nome": "Pedro Santos",
                "funcao": "DevOps Engineer",
                "prioridade": "low",
                "estado_processo": "initialization",
                "dias_atras": 0,
                "materiais": [
                    ("hardware", "Laptop - Dell Latitude 7440", "pending"),
                ],
                "contas": [],
            },
        ]

        for data in pedidos_data:
            pedido = models.PedidoOnboarding(
                data_entrada=date.today() - timedelta(days=data["dias_atras"]),
                estado_processo=data["estado_processo"],
                prioridade=data["prioridade"],
            )
            db.add(pedido)
            db.flush()  # get id_pedido

            colaborador = models.Colaborador(
                nome=data["nome"],
                funcao=data["funcao"],
                ativo=True,
                id_pedido=pedido.id_pedido,
            )
            db.add(colaborador)

            for categoria, descricao, estado in data["materiais"]:
                db.add(models.MaterialSoftware(
                    categoria=categoria,
                    descricao=descricao,
                    estado_stock=estado,
                    id_pedido=pedido.id_pedido,
                ))

            for plataforma, username in data["contas"]:
                db.add(models.ContaSistema(
                    plataforma=plataforma,
                    username=username,
                    data_criacao=date.today() - timedelta(days=data["dias_atras"]),
                    id_pedido=pedido.id_pedido,
                ))

        db.commit()
        print("Seed data inserted successfully.")
        print("Login with: admin / admin123  (is_admin=True)")
        print("        or: hr_user / hr12345 (is_admin=False)")

    finally:
        db.close()


if __name__ == "__main__":
    run()
