

from fastapi import FastAPI, HTTPException,Response

from app.schemas import DepartmentPostSchema, DepartmentPostSchema, EmployerPostSchema, EmployeePatchSchema, \
    FullDepartmentGetSchema, DepartmentPatchSchema
from app.services import Controller

app = FastAPI()
contr = Controller()


@app.get('/')
async def root():
    return {'message': 'connection is ok'}
@app.post("/departments/")
async def create_depart(body: DepartmentPostSchema)->DepartmentPostSchema:
    depart = contr.create_department(body)
    if isinstance(depart, str):
        raise HTTPException(status_code=400, detail=depart)
    return depart

@app.post("/departments/{id}/employees/")
async def create_employee(id, body: EmployerPostSchema)->EmployerPostSchema:
    employer = contr.create_employer_in_dep(id,body)
    if isinstance(employer, str):
        raise HTTPException(status_code=400, detail=employer)
    return employer


@app.get("/departments/{id}")
async def get_department(id: int)->FullDepartmentGetSchema:
    depart = contr.get_department(id)
    if isinstance(depart, str):
        raise HTTPException(status_code=400, detail=depart)
    return depart

@app.patch("/departments/{id}")
async def move_department(id: int, body: DepartmentPatchSchema)->DepartmentPostSchema:
    depart = contr.update_department(id,body)
    if isinstance(depart, str):
        raise HTTPException(status_code=400, detail=depart)
    return depart
@app.delete("/departments/{id}")
async def delete_department(id: int,mode='cascade'):
    error =  contr.delete_department(id,mode)
    if error:
        raise  HTTPException(status_code=400, detail=error)
    return Response(status_code=204)