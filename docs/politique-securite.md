# Politique de sécurité du pipeline CI/CD

Ce document fixe les règles appliquées par la chaîne DevSecOps : ce qui bloque une livraison,
comment déclarer une exception et comment traiter un faux positif.

## 1. Principe : audit d'abord, blocage ensuite

Chaque nouveau contrôle est d'abord ajouté en **mode audit** (il signale sans bloquer), puis passe
en **mode bloquant** une fois les résultats compris. C'est ce qui a été fait en phase 2.

## 2. Seuils bloquants (quality gates)

| Étape | Outil | Bloque si… |
|---|---|---|
| Poste du développeur | pre-commit (Gitleaks, Bandit) | secret détecté, problème Bandit HIGH |
| Secrets | Gitleaks | un secret est trouvé dans tout l'historique Git |
| SAST | Semgrep | une règle de sévérité **ERROR** |
| SAST | Bandit | un problème de sévérité **HIGH** |
| SCA | Trivy (fichiers) | une CVE **HIGH ou CRITICAL** avec correctif disponible |
| Dockerfile | Hadolint | tout avertissement (niveau *info* et plus) |
| IaC | Checkov | tout contrôle en échec non justifié (Dockerfile, workflows, Kubernetes) |
| Image | Trivy (image) | une CVE **HIGH ou CRITICAL** avec correctif disponible |
| DAST | OWASP ZAP | XSS (40012, 40014), injection SQL (40018), injection de commande (90020) |

Toutes les vérifications sont des **checks obligatoires** de la protection de la branche `main` :
aucune fusion n'est possible si l'un d'eux échoue.

Seules les images **construites sur `main`, scannées puis signées avec Cosign** sont publiées dans GHCR.

## 3. Délais de correction (selon la sévérité)

| Sévérité | Délai maximal |
|---|---|
| Critique | 24 h |
| Haute | 7 jours |
| Moyenne | 30 jours |
| Basse | prochaine version |

## 4. Exceptions acceptées

Une exception est toujours **écrite à côté du code concerné**, avec sa justification, et revue en PR.

| Contrôle | Où | Justification |
|---|---|---|
| CKV_K8S_40 (UID élevé) | `k8s/10-postgres.yaml` | l'image officielle postgres alpine utilise l'UID fixe 70 |
| CKV_K8S_35 (secrets en fichiers) | `k8s/10-postgres.yaml`, `k8s/20-app.yaml` | l'image postgres et l'application lisent leurs secrets depuis l'environnement |
| CKV_K8S_43 (image par digest) | `k8s/20-app.yaml` | préproduction : image chargée localement dans kind, tag = SHA du commit |
| CKV_K8S_15 (pull policy Always) | `k8s/20-app.yaml` | préproduction : image chargée localement, pas de registre |
| `--ignore-unfixed` (Trivy) | `ci.yml` | une CVE sans correctif publié ne peut pas être corrigée ; elle reste visible dans l'onglet Security |
| Alertes ZAP de niveau WARN | `.zap/rules.tsv` | signalées dans le rapport, non bloquantes ; traitées selon les délais ci-dessus |

## 5. Gestion des faux positifs

1. Vérifier manuellement l'alerte (reproduire, lire le code).
2. Si c'est un faux positif, le marquer **au plus près du code**, avec une justification :
   - Semgrep : commentaire `# nosemgrep: <id-de-règle>` ;
   - Bandit : commentaire `# nosec <id>` ;
   - Checkov : annotation `checkov.io/skipN: <ID>=<raison>` (Kubernetes) ou `# checkov:skip=<ID>:<raison>` ;
   - Trivy : ligne dans `.trivyignore` avec la CVE et la raison ;
   - ZAP : règle passée à `IGNORE` dans `.zap/rules.tsv`.
3. L'exception passe en revue de code (Pull Request) comme n'importe quelle modification.
4. Dans l'onglet **Security → Code scanning**, l'alerte est fermée en « False positive » avec un commentaire.

## 6. Sécurité de la chaîne elle-même

- Actions GitHub épinglées par **SHA de commit** et images d'outils épinglées par **digest**.
- Permissions du jeton `GITHUB_TOKEN` en **lecture seule par défaut**, élargies job par job.
- `harden-runner` journalise les connexions réseau sortantes de chaque job.
- Signature **Cosign sans clé** (OIDC) : aucune clé privée à stocker.
- Secrets de préproduction générés à chaque exécution, jamais stockés dans le dépôt.
- Dependabot met à jour dépendances, actions et image de base ; chaque mise à jour repasse tout le pipeline.
- OpenSSF Scorecard évalue chaque semaine la posture de sécurité du dépôt.
