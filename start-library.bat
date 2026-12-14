@echo off

cd /d E:\Dev\projects\DJANGO\library_management

call .venv\Scripts\activate

start cmd /k "python manage.py tailwind start"

start cmd /k "python manage.py runserver 0.0.0.0:8080"

timeout /t 5 > nul

start http://192.168.10.240:8080

exit