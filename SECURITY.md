# Politique de sécurité

## Signaler une vulnérabilité

Merci de **ne pas ouvrir d'issue publique** pour une vulnérabilité.
Utilisez le signalement privé de GitHub : onglet **Security → Report a vulnerability**.

Nous accusons réception sous 72 h et indiquons un délai de correction selon la sévérité
(voir `docs/politique-securite.md`).

## Versions supportées

Seule la dernière version publiée depuis la branche `main`
(image `ghcr.io/amineelmallouki12/devsecops-projet-cloud`, signée avec Cosign) est supportée.

## Vérifier l'image

```bash
cosign verify ghcr.io/amineelmallouki12/devsecops-projet-cloud@<digest> \
  --certificate-identity-regexp "https://github.com/AmineElMallouki12/devsecops-projet-cloud/" \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

> Projet pédagogique (EMSI). L'application contenait au départ des vulnérabilités
> volontaires, détectées puis corrigées par la chaîne DevSecOps.
