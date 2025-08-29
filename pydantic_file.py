from pydantic import BaseModel, Field


class Register_important(BaseModel):
    password: str = Field(..., min_length=1,
                          description="Пароль должен содержать больше 1 символа")
    username: str = Field(..., min_length=1,
                          description="Имя должно содержать больше 1 символа")


class Add_homework_important(BaseModel):
    housework: str = Field(..., min_length=1,
                           description="Задача должна иметь больше 1 символа")
    username: str = Field(..., min_length=1,
                          description="Имя должно содержать больше 1 символа")


class Only_user(BaseModel):
    username: str = Field(..., min_length=1,
                          description="Имя должно содержать больше 1 символа")


class Lines(BaseModel):
        lines: str = Field(..., min_length=1,
                          description="Задание должно содержать больше 1 символа")
