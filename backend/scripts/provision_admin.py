"""Provision the first administrator for the legacy organization.

Run from backend/ with PROJETA_BOOTSTRAP_ADMIN_EMAIL, PROJETA_BOOTSTRAP_ADMIN_NAME
and PROJETA_BOOTSTRAP_ADMIN_PASSWORD set in the environment.
"""
import os
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models import Membership, Organization, User
from app.security import hash_password

LEGACY_ORG_NAME = "Organisation historique PROJETA AI"

def main():
    email = os.getenv("PROJETA_BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
    full_name = os.getenv("PROJETA_BOOTSTRAP_ADMIN_NAME", "").strip()
    password = os.getenv("PROJETA_BOOTSTRAP_ADMIN_PASSWORD", "")
    if not email or not full_name or not password:
        raise SystemExit("Définir PROJETA_BOOTSTRAP_ADMIN_EMAIL, PROJETA_BOOTSTRAP_ADMIN_NAME et PROJETA_BOOTSTRAP_ADMIN_PASSWORD.")
    with SessionLocal() as db:
        organization_id = os.getenv("PROJETA_BOOTSTRAP_ORGANIZATION_ID")
        if organization_id:
            organization = db.get(Organization, int(organization_id))
        else:
            organization = db.scalar(select(Organization).where(Organization.name == LEGACY_ORG_NAME))
            if organization is None:
                organization = Organization(name=LEGACY_ORG_NAME)
                db.add(organization)
                db.flush()
        if organization is None:
            raise SystemExit("Organisation cible introuvable.")
        existing = db.scalar(select(User).where(User.email == email))
        if existing is not None:
            raise SystemExit("Cette adresse existe déjà. Aucun compte n'a été modifié.")
        user = User(full_name=full_name, email=email, password_hash=hash_password(password), organization_id=organization.id, is_active=True)
        db.add(user)
        db.flush()
        db.add(Membership(user_id=user.id, organization_id=organization.id, role="admin", is_active=True))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise SystemExit("Échec de création : vérifier l'adresse et l'organisation.")
        print("Administrateur créé pour l'organisation ID " + str(organization.id) + ". Le mot de passe n'est pas affiché.")

if __name__ == "__main__":
    main()
