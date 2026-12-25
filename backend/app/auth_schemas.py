from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr

class OrganizationRegister(BaseModel):
    organization_name: str = Field(min_length=2, max_length=180)
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    password: SecretStr

class LoginInput(BaseModel):
    email: EmailStr
    password: SecretStr

class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    password: SecretStr
    role: str = Field(pattern="^(admin|project_manager|editor|reviewer|viewer)$")

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: EmailStr
    organization_id: int
    is_active: bool

class TokenRead(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserRead
    role: str
