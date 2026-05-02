from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from app.rag.qdrant_client import qdrant_manager

router = APIRouter()


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="未选择文件")

    content_bytes = await file.read()
    try:
        content = content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        try:
            content = content_bytes.decode("gbk")
        except UnicodeDecodeError:
            content = content_bytes.decode("latin-1")

    results = await qdrant_manager.add_documents_from_file(content, file.filename)
    success_count = sum(1 for r in results if r["success"])
    total_chunks = len(results)

    return {
        "filename": file.filename,
        "total_chunks": total_chunks,
        "success_chunks": success_count,
        "status": "success" if success_count > 0 else "failed",
        "message": f"文件已分{total_chunks}段存入向量库，成功{success_count}段"
    }


@router.post("/batch")
async def upload_files(files: List[UploadFile] = File(...)):
    results = []
    for file in files:
        content_bytes = await file.read()
        try:
            content = content_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                content = content_bytes.decode("gbk")
            except UnicodeDecodeError:
                content = content_bytes.decode("latin-1")

        file_results = await qdrant_manager.add_documents_from_file(content, file.filename)
        success_count = sum(1 for r in file_results if r["success"])
        results.append({
            "filename": file.filename,
            "total_chunks": len(file_results),
            "success_chunks": success_count,
        })

    return {"files": results, "status": "success"}


@router.get("/status")
async def vector_db_status():
    return qdrant_manager.health_check()
