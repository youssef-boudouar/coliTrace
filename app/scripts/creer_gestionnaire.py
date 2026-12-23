import argparse
import getpass
import sys

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
# Import every model so the foreign keys of utilisateurs resolve outside the FastAPI app.
from app.modules.clients import models as _clients_models  # noqa: F401
from app.modules.livreurs import models as _livreurs_models  # noqa: F401
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository

MIN_LENGTH = 8
MAX_BYTES = 72  # bcrypt limit


class ManagerAlreadyExists(Exception):
    pass


def validate_password(password: str) -> None:
    if len(password) < MIN_LENGTH:
        raise ValueError(f"Le mot de passe doit contenir au moins {MIN_LENGTH} caractères.")
    if len(password.encode("utf-8")) > MAX_BYTES:
        raise ValueError(f"Le mot de passe ne doit pas dépasser {MAX_BYTES} octets (UTF-8).")


def create_manager(session: Session, email: str, password: str) -> Utilisateur:
    email = email.strip().lower()
    validate_password(password)
    repo = UtilisateurRepository(session)
    if repo.get_by_email(email) is not None:
        raise ManagerAlreadyExists(email)
    manager = repo.add(
        Utilisateur(
            email=email,
            mot_de_passe_hash=hash_password(password),
            role=RoleUtilisateur.GESTIONNAIRE,
        )
    )
    session.commit()
    return manager


def main() -> int:
    parser = argparse.ArgumentParser(description="Créer le premier gestionnaire.")
    parser.add_argument("--email", required=True, help="Email du gestionnaire")
    args = parser.parse_args()

    password = getpass.getpass("Mot de passe : ")
    confirmation = getpass.getpass("Confirmer le mot de passe : ")
    if password != confirmation:
        print("Erreur : les mots de passe ne correspondent pas.", file=sys.stderr)
        return 1
    try:
        validate_password(password)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1

    with SessionLocal() as session:
        try:
            manager = create_manager(session, args.email, password)
        except ManagerAlreadyExists:
            print(f"Erreur : l'email {args.email.strip().lower()} existe déjà. Aucun compte créé.", file=sys.stderr)
            return 1
        print(f"Gestionnaire créé : {manager.email} (id {manager.id}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
