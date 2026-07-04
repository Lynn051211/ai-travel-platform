from pydantic import BaseModel, Field, ConfigDict


class RegisterRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    username: str = Field(pattern=r"^[a-zA-Z0-9一-龥]{6,20}$")
    phone: str = Field(pattern=r"^1(3[0-9]|4[5-9]|5[0-35-9]|6[56]|7[0-8]|8[0-9]|9[1-35-9])\d{8}$")
    sms_code: str = Field(pattern=r"^\d{6}$", validation_alias="smsCode")
    password: str = Field(min_length=6, max_length=20)
    confirm_password: str = Field(validation_alias="confirmPassword")


class LoginRequest(BaseModel):
    username: str
    password: str
    captcha: str = Field(pattern=r"^[a-zA-Z0-9]{4}$")


class UserResponse(BaseModel):
    id: int
    username: str
    phone: str
    nickname: str = ""
    avatar_url: str = ""
    role: str
    is_banned: bool = False
    ban_until: str | None = None
    created_at: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UpdateProfileRequest(BaseModel):
    nickname: str = Field(max_length=50)


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=20)
    captcha: str = Field(min_length=4, max_length=4)


class ForgotSendCodeRequest(BaseModel):
    username: str = Field(min_length=1)
    phone: str = Field(min_length=1)


class ForgotResetRequest(BaseModel):
    username: str = Field(min_length=1)
    phone: str = Field(min_length=1)
    code: str = Field(min_length=1)
    new_password: str = Field(min_length=6, max_length=20)
