from fastapi import FastAPI

from app.schemas import DepartmentPostSchema, DepartmentSchema, EmployerPostSchema, EmployeePatchSchema

app = FastAPI()

@app.post("/departments/")
async def create_depart(body: DepartmentPostSchema)->DepartmentSchema:
    pass


@app.post("/departments/{id}/employees/")
async def create_employee(body: EmployerPostSchema)->EmployerPostSchema:
    pass


@app.get("/departments/{id}")
async def get_department(id: int)->DepartmentSchema:
    pass

@app.patch("/departments/{id}")
async def move_department(id: int, body: EmployeePatchSchema)->EmployeePatchSchema:
    pass

@app.delete("/departments/{id}")
async def delete_department(id: int):
    pass