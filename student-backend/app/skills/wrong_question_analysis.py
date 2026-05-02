from typing import Dict, Any, List
from sqlalchemy import select
from app.database.connection import async_session
from app.database.models import Exam
from app.llm_client import llm_client_manager
from app.config import settings

class WrongQuestionAnalysisSkill:
    name = "wrong_question_analysis"
    description = "分析学生错题，提供解题思路和同类题型推荐"

    async def execute(self, student_id: int, subject: str = "") -> Dict[str, Any]:
        async with async_session() as session:
            query = select(Exam).where(Exam.student_id == student_id)
            if subject:
                query = query.where(Exam.subject == subject)

            result = await session.execute(query)
            exams = result.scalars().all()

            all_wrong = []
            for exam in exams:
                for wq in (exam.wrong_questions or []):
                    all_wrong.append({
                        "exam_name": exam.exam_name,
                        "subject": exam.subject,
                        "question": wq if isinstance(wq, str) else str(wq)
                    })

            if not all_wrong:
                return {"message": "暂无错题记录，继续保持！", "analysis": ""}

            wrong_text = "\n".join([f"- [{wq['subject']}] {wq['question']}" for wq in all_wrong[:10]])

            client = llm_client_manager.get_default_client()
            response = await client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{
                    "role": "user",
                    "content": f"""请分析以下错题，提供解题思路：

错题列表：
{wrong_text}

要求：
1. 按知识点归类错题
2. 分析每类错题的可能原因
3. 提供解题思路和方法
4. 推荐同类练习题方向
5. 用鼓励的语气，告诉学生犯错是学习的一部分"""
                }],
                temperature=0.7,
            )

            return {
                "wrong_count": len(all_wrong),
                "analysis": response.choices[0].message.content
            }

wrong_question_analysis_skill = WrongQuestionAnalysisSkill()
