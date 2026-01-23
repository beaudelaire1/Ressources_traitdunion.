"""
Exemples d'utilisation du module email pour Ressources Trait d'Union.

Ce fichier contient des exemples pratiques d'utilisation de l'API email.
"""
from django.template.loader import render_to_string


def example_simple_email():
    """Exemple d'envoi d'un email simple."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    result = send_transactional_email(
        to_email='client@example.com',
        subject='Bienvenue !',
        html_content='<h1>Bonjour et bienvenue sur notre plateforme</h1>',
    )
    
    if result['success']:
        print(f"✓ Email envoyé avec succès. ID: {result['message_id']}")
    else:
        print(f"✗ Erreur lors de l'envoi: {result['error']}")
    
    return result


def example_email_with_attachment():
    """Exemple d'envoi d'email avec pièce jointe PDF."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    # Lire le fichier PDF (exemple)
    with open('/path/to/facture.pdf', 'rb') as f:
        pdf_content = f.read()
    
    result = send_transactional_email(
        to_email='client@example.com',
        subject='Votre facture - Janvier 2024',
        html_content='<p>Veuillez trouver votre facture en pièce jointe.</p>',
        attachments=[{
            'name': 'facture_janvier_2024.pdf',
            'content': pdf_content
        }],
        tags=['facture', 'comptabilite']
    )
    
    return result


def example_welcome_email(user):
    """Exemple: Email de bienvenue avec template."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    html_content = render_to_string('emails/notification_generic.html', {
        'title': f'Bienvenue {user.first_name} !',
        'message': 'Votre compte a été créé avec succès. '
                  'Vous pouvez maintenant accéder à votre tableau de bord.',
        'action_url': f'https://example.com/dashboard',
        'action_text': 'Accéder au tableau de bord',
        'footer_text': 'Si vous avez des questions, n\'hésitez pas à nous contacter.',
    })
    
    result = send_transactional_email(
        to_email=user.email,
        subject='Bienvenue sur notre plateforme',
        html_content=html_content,
        tags=['onboarding', 'welcome'],
    )
    
    return result


def example_quote_email(quote):
    """Exemple: Envoi d'un devis avec template professionnel."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    # Préparer les données du devis
    context = {
        'quote': {
            'number': quote.number,
            'date': quote.created_at.strftime('%d/%m/%Y'),
            'valid_until': quote.valid_until.strftime('%d/%m/%Y'),
            'total_ht': quote.total_ht,
            'total_ttc': quote.total_ttc,
        },
        'client': {
            'name': quote.client.name,
            'email': quote.client.email,
            'address': quote.client.address,
        },
        'company': {
            'name': 'Votre Entreprise',
            'address': '123 rue Example, 75001 Paris',
            'siret': '123 456 789 00010',
            'phone': '+33 1 23 45 67 89',
            'email': 'contact@example.com',
        },
        'items': [
            {
                'description': item.description,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'total': item.total,
            }
            for item in quote.items.all()
        ],
        'notes': quote.notes,
    }
    
    html_content = render_to_string('emails/modele_quote.html', context)
    
    # Générer le PDF (exemple avec une fonction fictive)
    # pdf_content = generate_quote_pdf(quote)
    
    result = send_transactional_email(
        to_email=quote.client.email,
        subject=f'Devis {quote.number} - {quote.client.name}',
        html_content=html_content,
        # attachments=[{
        #     'name': f'devis_{quote.number}.pdf',
        #     'content': pdf_content,
        # }],
        tags=['devis', 'commercial'],
    )
    
    return result


def example_invoice_email(invoice):
    """Exemple: Envoi d'une facture."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    context = {
        'invoice': {
            'number': invoice.number,
            'date': invoice.created_at.strftime('%d/%m/%Y'),
            'due_date': invoice.due_date.strftime('%d/%m/%Y'),
            'total_ht': invoice.total_ht,
            'vat': invoice.vat_amount,
            'total_ttc': invoice.total_ttc,
        },
        'client': {
            'name': invoice.client.name,
            'address': invoice.client.address,
            'siret': invoice.client.siret,
        },
        'company': {
            'name': 'Votre Entreprise',
            'address': '123 rue Example, 75001 Paris',
            'iban': 'FR76 1234 5678 9012 3456 7890 123',
            'bic': 'EXAMPLEXXX',
        },
        'items': [
            {
                'description': item.description,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'total': item.total,
            }
            for item in invoice.items.all()
        ],
        'payment_url': f'https://example.com/invoices/{invoice.id}/pay',
    }
    
    html_content = render_to_string('emails/modele_invoice.html', context)
    
    result = send_transactional_email(
        to_email=invoice.client.email,
        subject=f'Facture {invoice.number}',
        html_content=html_content,
        tags=['facture', 'paiement'],
    )
    
    return result


def example_notification_email(user, notification_type, message):
    """Exemple: Notification générique."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    context = {
        'title': notification_type.title(),
        'message': message,
        'action_url': 'https://example.com/notifications',
        'action_text': 'Voir les notifications',
    }
    
    html_content = render_to_string('emails/notification_generic.html', context)
    
    result = send_transactional_email(
        to_email=user.email,
        subject=f'Notification: {notification_type}',
        html_content=html_content,
        tags=['notification', notification_type],
    )
    
    return result


def example_prospection_email(prospect):
    """Exemple: Email de prospection commerciale."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    context = {
        'recipient_name': prospect.first_name,
        'recipient_company': prospect.company,
        'sender_name': 'Marie Martin',
        'sender_title': 'Directrice Commerciale',
        'services': [
            'Développement web sur mesure',
            'Applications mobiles iOS et Android',
            'Consulting technique et audit',
            'Formation et accompagnement',
        ],
        'meeting_url': 'https://calendly.com/yourcompany/meeting',
        'company_name': 'Trait d\'Union Studio',
        'company_website': 'https://traitdunion.com',
    }
    
    html_content = render_to_string('emails/prospection.html', context)
    
    result = send_transactional_email(
        to_email=prospect.email,
        subject='Développement web sur mesure - Trait d\'Union Studio',
        html_content=html_content,
        reply_to='marie.martin@example.com',
        tags=['prospection', 'commercial'],
    )
    
    return result


def example_using_brevo_service_directly():
    """Exemple: Utilisation directe du service Brevo."""
    from ressources_traitdunion.utils.email import brevo_service
    
    # Vérifier si Brevo est configuré
    if not brevo_service.is_configured():
        print("⚠ Brevo n'est pas configuré. Configurez BREVO_API_KEY dans vos settings.")
        return None
    
    # Envoyer un email
    result = brevo_service.send_email(
        to_email='client@example.com',
        subject='Test Brevo',
        html_content='<h1>Test</h1><p>Ceci est un test.</p>',
        to_name='Jean Dupont',
        from_name='Mon Entreprise',
        reply_to='contact@example.com',
        tags=['test', 'dev'],
    )
    
    return result


def example_using_brevo_template():
    """Exemple: Utilisation d'un template Brevo (géré dans l'interface Brevo)."""
    from ressources_traitdunion.utils.email import brevo_service
    
    # Les templates Brevo ont des IDs et des paramètres définis dans l'interface
    result = brevo_service.send_email_with_template(
        to_email='client@example.com',
        template_id=1,  # ID du template dans Brevo
        params={
            'FIRSTNAME': 'Jean',
            'LASTNAME': 'Dupont',
            'ORDER_ID': '12345',
            'ORDER_AMOUNT': '99.99',
            'ORDER_DATE': '2024-01-20',
        },
        to_name='Jean Dupont',
    )
    
    return result


def example_simple_text_email():
    """Exemple: Email texte simple (sans HTML)."""
    from ressources_traitdunion.utils.email import send_simple_email
    
    success = send_simple_email(
        to_email='client@example.com',
        subject='Message simple',
        text_body='Ceci est un message en texte brut.\n\nCordialement,\nL\'équipe',
    )
    
    if success:
        print("✓ Email envoyé")
    else:
        print("✗ Erreur lors de l'envoi")
    
    return success


def example_batch_emails(users):
    """Exemple: Envoi d'emails en lot (newsletter, etc.)."""
    from ressources_traitdunion.utils.email import send_transactional_email
    
    results = []
    
    for user in users:
        html_content = render_to_string('emails/modele_email_premium.html', {
            'user_name': user.get_full_name(),
            'header_title': 'Nouvelle fonctionnalité disponible !',
            'content': 'Découvrez notre nouvelle fonctionnalité...',
        })
        
        result = send_transactional_email(
            to_email=user.email,
            subject='Nouvelle fonctionnalité',
            html_content=html_content,
            tags=['newsletter', 'feature-announcement'],
        )
        
        results.append({
            'user': user.email,
            'success': result.get('success', False),
            'message_id': result.get('message_id'),
        })
    
    return results


# ============================================================================
# Intégration avec Celery (pour envoi asynchrone)
# ============================================================================

def example_celery_task():
    """
    Exemple: Tâche Celery pour envoi asynchrone.
    
    À ajouter dans votre fichier tasks.py:
    """
    from celery import shared_task
    from ressources_traitdunion.utils.email import send_transactional_email
    
    @shared_task
    def send_async_email(to_email, subject, html_content, **kwargs):
        """Envoie un email de manière asynchrone."""
        return send_transactional_email(
            to_email=to_email,
            subject=subject,
            html_content=html_content,
            **kwargs
        )
    
    # Utilisation:
    # send_async_email.delay(
    #     'client@example.com',
    #     'Sujet',
    #     '<h1>Contenu</h1>'
    # )
    
    return send_async_email


# ============================================================================
# Tests
# ============================================================================

if __name__ == '__main__':
    """
    Pour tester les exemples, exécutez ce fichier avec Django:
    
        python manage.py shell
        >>> from utils.email.examples import example_simple_email
        >>> example_simple_email()
    """
    print("Ce fichier contient des exemples d'utilisation.")
    print("Importez les fonctions dans votre code Django.")
    print("\nExemple:")
    print("  from ressources_traitdunion.utils.email.examples import example_simple_email")
    print("  example_simple_email()")
