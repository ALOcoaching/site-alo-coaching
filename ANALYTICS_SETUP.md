# Mise en place de la mesure d'audience ALO

Le site dispose maintenant de points d'instrumentation (`data-track`) et émet des événements DOM `alo:conversion`. Aucun cookie n'est déposé et aucune donnée n'est envoyée par défaut.

## Activation de la collecte

La collecte réelle nécessite de choisir un fournisseur et de disposer de son identifiant / de sa configuration :
- **Plausible** : solution simple, orientée confidentialité, avec un domaine déclaré et un script de suivi.
- **Matomo** : davantage de contrôle, avec hébergement ou offre cloud.
- **Google Analytics 4** : nécessite un identifiant de mesure et une configuration du consentement adaptée.

Ne pas activer un outil de mesure non essentiel avant d'avoir défini la configuration de confidentialité et, si nécessaire, le recueil du consentement. Ne jamais transmettre de nom, d'adresse e-mail, de téléphone ou de contenu de formulaire dans les événements.

## Événements instrumentés

- `contact_hero` : CTA principal de l'accueil.
- `formations_home` : accès aux formations depuis l'accueil.
- `contact_formations` : demande de devis depuis les formations.
- `contact_coaching` : prise de contact depuis le coaching.
- `lead_magnet_blog` : accès au guide depuis le blog.

Les événements sont émis localement sous la forme `alo:conversion`. Si la fonction globale `plausible` est présente, ils lui sont également transmis.
