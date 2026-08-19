@echo off

start "Backend" cmd /k "cd /d D:\00jupters-notebook\00Computer-Vision\Enviroment\Project-Hacktaon\Ai-Hackathon2026\Backend && call ..\.venv\Scripts\activate && uvicorn app.main:app --reload"

start "Frontend" cmd /k "cd /d D:\00jupters-notebook\00Computer-Vision\Enviroment\Project-Hacktaon\Ai-Hackathon2026\Frontend && npm run dev"

exit