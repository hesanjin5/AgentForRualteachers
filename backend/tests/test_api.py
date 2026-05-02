import pytest
from unittest.mock import AsyncMock, MagicMock, patch


class TestHealthCheck:
    @pytest.mark.asyncio
    async def test_health(self):
        with patch("app.database.connection.init_db", new_callable=AsyncMock):
            from main import app
            from httpx import AsyncClient, ASGITransport
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/health")
                assert response.status_code == 200
                assert response.json()["status"] == "ok"


class TestSkillsAPI:
    @pytest.mark.asyncio
    async def test_list_skills(self):
        with patch("app.database.connection.init_db", new_callable=AsyncMock):
            from main import app
            from httpx import AsyncClient, ASGITransport
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                response = await client.get("/api/skills/")
                assert response.status_code == 200
