from pydantic import BaseModel, ConfigDict, model_validator

class Student(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        str_min_length=1
    )

    name: str
    email: str
    course: str

    @model_validator(mode="after")
    def check_email(self):
        if "@" not in self.email:
            raise ValueError("email is not valid")
        return self