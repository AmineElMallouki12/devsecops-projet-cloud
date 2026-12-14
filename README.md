# devsecops-projet-cloud

PFA 5e année CIR (EMSI) - Chaîne CI/CD sécurisée (DevSecOps).

Application de démonstration : API Flask + page web + PostgreSQL.
⚠️ Contient des vulnérabilités **volontaires** à des fins pédagogiques.

## Lancer en local
```bash
docker compose up --build
```
- Page web : http://localhost:5000
- API : http://localhost:5000/api/health , /api/users , /api/users/search?name=amine
