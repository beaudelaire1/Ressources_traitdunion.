# Email Utilities

Service d'envoi d'emails pour Ressources Trait d'Union utilisant l'API Brevo (ex-Sendinblue).

## Caractéristiques

- **API REST Brevo**: Optimisé pour les déploiements cloud (évite les blocages SMTP)
- **Gestion robuste des erreurs**: Retry automatique et logging détaillé
- **Support des pièces jointes**: PDF, images, etc.
- **Tracking intégré**: Tags et tracking des emails
- **Fallback Django**: Utilise EmailMessage si Brevo n'est pas configuré
- **Mode développement**: Affichage console en DEBUG mode

## Installation

### 1. Installer le package Brevo

```bash
pip install sib-api-v3-sdk
```

### 2. Configuration dans settings.py

```python
# Configuration Brevo
BREVO_API_KEY = env('BREVO_API_KEY', default='')
DEFAULT_FROM_EMAIL = 'contact@example.com'
DEFAULT_FROM_NAME = "Votre Entreprise"
```

### 3. Variables d'environnement

Ajoutez à votre `.env`:

```bash
BREVO_API_KEY=votre-clé-api-brevo
```

## Utilisation

### Envoyer un email simple

```python
from ressources_traitdunion.utils.email import send_transactional_email

result = send_transactional_email(
    to_email='client@example.com',
    subject='Bienvenue !',
    html_content='<h1>Bonjour et bienvenue</h1>',
)

if result['success']:
    print(f"Email envoyé: {result['message_id']}")
else:
    print(f"Erreur: {result['error']}")
```

### Envoyer un email avec pièce jointe

```python
from ressources_traitdunion.utils.email import send_transactional_email

# Lire le fichier PDF
with open('facture.pdf', 'rb') as f:
    pdf_content = f.read()

result = send_transactional_email(
    to_email='client@example.com',
    subject='Votre facture',
    html_content='<p>Veuillez trouver votre facture en pièce jointe.</p>',
    attachments=[{
        'name': 'facture.pdf',
        'content': pdf_content
    }]
)
```

### Envoyer un email avec un template Django

```python
from django.template.loader import render_to_string
from ressources_traitdunion.utils.email import send_transactional_email

# Utiliser un template email du package
html_content = render_to_string('emails/notification_generic.html', {
    'title': 'Nouveau message',
    'message': 'Vous avez reçu un nouveau message.',
    'action_url': 'https://example.com/messages',
    'action_text': 'Voir le message'
})

result = send_transactional_email(
    to_email='user@example.com',
    subject='Nouveau message',
    html_content=html_content,
)
```

### Utiliser le service directement

```python
from ressources_traitdunion.utils.email import brevo_service

# Vérifier si Brevo est configuré
if brevo_service.is_configured():
    result = brevo_service.send_email(
        to_email='client@example.com',
        subject='Test',
        html_content='<p>Email de test</p>',
        tags=['test', 'onboarding']
    )
```

### Envoyer avec un template Brevo (géré dans l'interface Brevo)

```python
from ressources_traitdunion.utils.email import brevo_service

result = brevo_service.send_email_with_template(
    to_email='client@example.com',
    template_id=1,  # ID du template dans Brevo
    params={
        'FIRSTNAME': 'Jean',
        'LASTNAME': 'Dupont',
        'ORDER_ID': '12345'
    }
)
```

### Alternative avec send_simple_email

```python
from ressources_traitdunion.utils.email import send_simple_email

# Fonction compatible avec django.core.mail.send_mail
success = send_simple_email(
    to_email='client@example.com',
    subject='Message simple',
    text_body='Ceci est un message en texte brut',
    html_body='<p>Ceci est un message <strong>HTML</strong></p>',
)
```

## Templates Email Disponibles

Le package inclut plusieurs templates email pré-conçus dans `templates/emails/`:

### 1. notification_generic.html
Template générique pour notifications avec bouton d'action.

Variables de contexte:
- `title`: Titre de la notification
- `message`: Message principal
- `action_url`: URL du bouton (optionnel)
- `action_text`: Texte du bouton (optionnel)

### 2. modele_email_premium.html
Template premium pour emails marketing ou newsletters.

### 3. modele_quote.html / new_quote.html
Templates pour l'envoi de devis.

Variables de contexte:
- `quote`: Objet devis avec numéro, date, items, total, etc.
- `client`: Informations client
- `company`: Informations entreprise

### 4. modele_invoice.html
Template pour l'envoi de factures.

Variables de contexte:
- `invoice`: Objet facture
- `items`: Liste des items
- `client`: Informations client

### 5. prospection.html
Template pour emails de prospection commerciale.

## Gestion des erreurs

Le service retourne toujours un dictionnaire avec les clés suivantes:

```python
{
    'success': True,  # ou False
    'message_id': 'xxx',  # ID du message Brevo (si succès)
    'error': 'message d\'erreur',  # Si échec
    'status_code': 400  # Code HTTP d'erreur (si échec API)
}
```

## Mode développement

En mode `DEBUG=True`, si Brevo n'est pas configuré, les emails sont affichés dans la console:

```
============================================================
[DEV EMAIL] To: test@example.com
[DEV EMAIL] Subject: Test Email
============================================================
```

## Logging

Le service utilise le logger `__name__` pour enregistrer:
- Les envois réussis (INFO)
- Les erreurs API (ERROR)
- Les avertissements de configuration (WARNING)

Configuration recommandée dans settings:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'ressources_traitdunion.utils.email': {
            'handlers': ['console'],
            'level': 'INFO',
        },
    },
}
```

## Support

Pour toute question sur l'utilisation de ce module, consultez:
- [Documentation Brevo API](https://developers.brevo.com/)
- [Documentation Django Email](https://docs.djangoproject.com/en/stable/topics/email/)
