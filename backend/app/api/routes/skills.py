from fastapi import APIRouter, HTTPException
from app.skills.registry import skill_registry
from app.skills.study_analysis import StudyAnalysisSkill
from app.skills.lesson_plan import LessonPlanSkill

router = APIRouter()

skill_registry.register(StudyAnalysisSkill())
skill_registry.register(LessonPlanSkill())

@router.get("/")
async def list_skills():
    return skill_registry.list_skills()

@router.post("/execute")
async def execute_skill(name: str, params: dict = None):
    try:
        result = await skill_registry.execute(name, **(params or {}))
        return {"skill": name, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
