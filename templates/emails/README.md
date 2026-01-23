# Email Templates

Collection de templates d'emails HTML prêts à l'emploi pour Ressources Trait d'Union.

## Templates disponibles

### 1. notification_generic.html
Template générique pour toutes notifications transactionnelles.

**Usage:**
```python
from django.template.loader import render_to_string

html = render_to_string('emails/notification_generic.html', {
    'title': 'Bienvenue sur notre plateforme',
    'message': 'Votre compte a été créé avec succès.',
    'action_url': 'https://example.com/dashboard',
    'action_text': 'Accéder au tableau de bord',
    'footer_text': 'Si vous avez des questions, contactez-nous.'
})
```

**Variables:**
- `title` (required): Titre principal
- `message` (required): Message de la notification
- `action_url` (optional): URL du bouton d'action
- `action_text` (optional): Texte du bouton
- `footer_text` (optional): Texte du pied de page

---

### 2. modele_email_premium.html
Template premium élégant pour emails marketing et newsletters.

**Usage:**
```python
html = render_to_string('emails/modele_email_premium.html', {
    'header_title': 'Nouvelle fonctionnalité',
    'hero_image': 'https://example.com/img/hero.jpg',
    'content_blocks': [
        {'title': 'Bloc 1', 'text': '...'},
        {'title': 'Bloc 2', 'text': '...'},
    ],
    'cta_url': 'https://example.com/feature',
    'cta_text': 'Découvrir',
})
```

---

### 3. modele_quote.html
Template professionnel pour l'envoi de devis détaillés.

**Usage:**
```python
html = render_to_string('emails/modele_quote.html', {
    'quote': {
        'number': 'DEV-2024-001',
        'date': '2024-01-15',
        'valid_until': '2024-02-15',
        'total_ht': 5000.00,
        'total_ttc': 6000.00,
    },
    'client': {
        'name': 'Client SAS',
        'email': 'contact@client.com',
    },
    'company': {
        'name': 'Votre Entreprise',
        'address': '123 rue Example',
        'siret': '123 456 789 00010',
    },
    'items': [
        {
            'description': 'Développement site web',
            'quantity': 1,
            'unit_price': 5000.00,
            'total': 5000.00,
        }
    ]
})
```

**Variables:**
- `quote`: Objet devis (numéro, dates, montants)
- `client`: Informations client
- `company`: Informations entreprise
- `items`: Liste des lignes du devis
- `notes`: Notes additionnelles (optional)

---

### 4. new_quote.html
Version simplifiée du template de devis pour notifications rapides.

**Usage:**
```python
html = render_to_string('emails/new_quote.html', {
    'quote_number': 'Q-2024-001',
    'client_name': 'Jean Dupont',
    'total_amount': 2500.00,
    'download_url': 'https://example.com/quotes/download/123',
})
```

---

### 5. modele_invoice.html
Template professionnel pour factures.

**Usage:**
```python
html = render_to_string('emails/modele_invoice.html', {
    'invoice': {
        'number': 'F-2024-001',
        'date': '2024-01-20',
        'due_date': '2024-02-20',
        'total_ht': 5000.00,
        'vat': 1000.00,
        'total_ttc': 6000.00,
    },
    'client': {
        'name': 'Client SAS',
        'address': '456 avenue Client',
        'siret': '987 654 321 00020',
    },
    'company': {
        'name': 'Votre Entreprise',
        'address': '123 rue Example',
        'iban': 'FR76 1234 5678 9012 3456 7890 123',
    },
    'items': [
        {
            'description': 'Prestation de service',
            'quantity': 1,
            'unit_price': 5000.00,
            'total': 5000.00,
        }
    ],
    'payment_url': 'https://example.com/invoices/pay/123',
})
```

---

### 6. prospection.html
Template pour emails de prospection commerciale.

**Usage:**
```python
html = render_to_string('emails/prospection.html', {
    'recipient_name': 'Jean Dupont',
    'recipient_company': 'ABC Corporation',
    'sender_name': 'Marie Martin',
    'sender_title': 'Directrice Commerciale',
    'services': [
        'Développement web',
        'Applications mobiles',
        'Consulting technique'
    ],
    'meeting_url': 'https://calendly.com/yourcompany/meeting',
})
```

**Variables:**
- `recipient_name`: Nom du prospect
- `recipient_company`: Entreprise du prospect
- `sender_name`: Nom de l'expéditeur
- `sender_title`: Poste de l'expéditeur
- `services`: Liste des services proposés
- `meeting_url`: URL pour prendre rendez-vous

---

## Personnalisation

Tous les templates utilisent des styles inline pour une compatibilité maximale avec les clients email.

### Variables communes à tous les templates

Ces variables sont disponibles dans tous les templates:

```python
{
    'company_name': 'Trait d\'Union Studio',  # Nom de l'entreprise
    'company_logo': 'https://...',  # URL du logo
    'company_website': 'https://traitdunion.com',
    'company_email': 'contact@traitdunion.com',
    'company_phone': '+33 X XX XX XX XX',
    'unsubscribe_url': 'https://...',  # Pour les newsletters
}
```

### Surcharger les templates

Pour personnaliser un template, créez une copie dans votre projet Django:

```
your_project/
  templates/
    emails/
      notification_generic.html  # Votre version personnalisée
```

Django utilisera automatiquement votre version si elle existe.

## Bonnes pratiques

1. **Toujours inclure une version texte**: Pour les clients email qui n'affichent pas le HTML
2. **Tester dans plusieurs clients**: Gmail, Outlook, Apple Mail, etc.
3. **Optimiser les images**: Héberger sur un CDN et compresser
4. **Liens de désabonnement**: Obligatoires pour les emails marketing
5. **Prévisualisation**: Utiliser des services comme Litmus ou Email on Acid

## Exemples d'utilisation

### Envoyer une notification de bienvenue

```python
from django.template.loader import render_to_string
from ressources_traitdunion.utils.email import send_transactional_email

def send_welcome_email(user):
    html = render_to_string('emails/notification_generic.html', {
        'title': f'Bienvenue {user.first_name} !',
        'message': 'Votre compte a été créé avec succès.',
        'action_url': f'https://example.com/users/{user.id}/verify',
        'action_text': 'Vérifier mon email',
    })
    
    return send_transactional_email(
        to_email=user.email,
        subject='Bienvenue sur notre plateforme',
        html_content=html,
    )
```

### Envoyer un devis

```python
def send_quote_email(quote):
    html = render_to_string('emails/modele_quote.html', {
        'quote': quote,
        'client': quote.client,
        'company': get_company_settings(),
        'items': quote.items.all(),
    })
    
    # Générer le PDF du devis
    pdf_content = generate_quote_pdf(quote)
    
    return send_transactional_email(
        to_email=quote.client.email,
        subject=f'Devis {quote.number}',
        html_content=html,
        attachments=[{
            'name': f'devis_{quote.number}.pdf',
            'content': pdf_content,
        }],
        tags=['quote', 'business'],
    )
```

## Support

Pour signaler un bug ou demander une fonctionnalité:
- GitHub Issues: https://github.com/beaudelaire1/Ressources_traitdunion/issues
- Email: contact@traitdunion.com
