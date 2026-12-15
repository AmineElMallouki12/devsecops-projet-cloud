# Dockerfile durci (phase 3)
# - multi-stage : les outils de build ne sont pas dans l'image finale
# - image de base "slim" (moins de paquets = moins de CVE)
# - utilisateur non root
# - serveur WSGI de production (gunicorn) au lieu du serveur de dev Flask

# ---------- Étape 1 : installation des dépendances ----------
# Image de base épinglée par digest (immuable) ; Dependabot propose les mises à jour
FROM python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d AS builder
ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# ---------- Étape 2 : image finale minimale ----------
FROM python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d
# Lie l'image publiée dans GHCR au dépôt GitHub (droits d'écriture du GITHUB_TOKEN)
LABEL org.opencontainers.image.source="https://github.com/AmineElMallouki12/devsecops-projet-cloud" \
      org.opencontainers.image.description="Application de démonstration DevSecOps (PFA EMSI)"
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
# - mise à jour de sécurité des paquets Debian (glibc, OpenSSL, zstd : CVE HIGH
#   corrigées par Debian mais pas encore intégrées dans l'image python:3.13-slim)
# - pip est inutile à l'exécution : on le supprime (il embarque sa propre copie
#   de urllib3 signalée par Trivy) -> surface d'attaque réduite
# hadolint ignore=DL3005
RUN apt-get update \
 && apt-get upgrade --yes \
 && rm -rf /var/lib/apt/lists/* \
 && python -m pip uninstall --yes pip \
 && groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --create-home --home-dir /home/app app
WORKDIR /app
COPY --from=builder /install /usr/local
COPY --chown=10001:10001 app/ ./app/
USER 10001:10001
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health')"]
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app.app:app"]
