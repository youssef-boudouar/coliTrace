from pydantic import BaseModel, ConfigDict, Field

class LivreurCreate(BaseModel):
    nom: str = Field(min_length=1, max_length=100)
    prenom: str = Field(min_length=1, max_length=100)
    telephone: str = Field(min_length=1, max_length=20)
    vehicule: str = Field(min_length=1, max_length=100)
    id_zone: int

class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: int | None = None

class LivreurRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    id_zone: int
