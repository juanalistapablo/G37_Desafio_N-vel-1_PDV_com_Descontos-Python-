\# Grupo 37: Sistema de Ocorrências do Condomínio

\## Como rodar no Windows



Na pasta do projeto, abra o PowerShell e execute:



```powershell

py -3.13 -m venv .venv

.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt

.\\.venv\\Scripts\\python.exe manage.py migrate

.\\.venv\\Scripts\\python.exe manage.py test ocorrencias

```



Resultado verificado no Windows com Python 3.13: 5 testes passaram.

