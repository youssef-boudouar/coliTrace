from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from app.modules.utilisateurs.models import RoleUtilisateur


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UtilisateurResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id : int
    email : str
    role : RoleUtilisateur
    date_creation : datetime
    id_livreur : int | None
    id_client_expediteur :  int | None


MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72  # bcrypt limit


class UtilisateurCreate(BaseModel):
    email: EmailStr = Field(max_length=255)
    mot_de_passe: str
    role: RoleUtilisateur
    id_livreur: int | None = None
    id_client_expediteur: int | None = None

    @field_validator("email")
    @classmethod
    def _lowercase_email(cls, value: str) -> str:
        return value.strip().lower()

    @field_validator("mot_de_passe")
    @classmethod
    def _check_password(cls, value: str) -> str:
        if len(value) < MIN_PASSWORD_LENGTH:
            raise ValueError(f"Le mot de passe doit contenir au moins {MIN_PASSWORD_LENGTH} caractères")
        if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise ValueError(f"Le mot de passe ne doit pas dépasser {MAX_PASSWORD_BYTES} octets (UTF-8)")
        return value

    @model_validator(mode="after")
    def _check_role_consistency(self):
        if self.role == RoleUtilisateur.LIVREUR:
            if self.id_livreur is None or self.id_client_expediteur is not None:
                raise ValueError("Un compte LIVREUR exige id_livreur et aucun id_client_expediteur")
        elif self.role == RoleUtilisateur.CLIENT:
            if self.id_client_expediteur is None or self.id_livreur is not None:
                raise ValueError("Un compte CLIENT exige id_client_expediteur et aucun id_livreur")
        elif self.id_livreur is not None or self.id_client_expediteur is not None:
            raise ValueError("Un compte GESTIONNAIRE ne doit référencer ni livreur ni client")
        return self
