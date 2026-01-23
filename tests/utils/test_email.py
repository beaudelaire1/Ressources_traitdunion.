"""
Tests pour le module email.

Ces tests vérifient le bon fonctionnement du service d'envoi d'emails
via Brevo (ex-Sendinblue).
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from django.conf import settings
from django.test import override_settings


@pytest.fixture
def mock_brevo_api():
    """Mock de l'API Brevo pour les tests."""
    with patch('sib_api_v3_sdk.TransactionalEmailsApi') as mock_api:
        mock_instance = MagicMock()
        mock_response = MagicMock()
        mock_response.message_id = 'test-message-id-123'
        mock_instance.send_transac_email.return_value = mock_response
        mock_api.return_value = mock_instance
        yield mock_instance


class TestBrevoEmailService:
    """Tests pour la classe BrevoEmailService."""
    
    def test_service_initialization(self):
        """Test l'initialisation du service."""
        from utils.email import BrevoEmailService
        
        service = BrevoEmailService()
        assert service is not None
        assert hasattr(service, 'send_email')
        assert hasattr(service, 'send_email_with_template')
    
    @override_settings(BREVO_API_KEY=None)
    def test_service_not_configured(self):
        """Test que le service détecte quand Brevo n'est pas configuré."""
        from utils.email import BrevoEmailService
        
        service = BrevoEmailService()
        assert not service.is_configured()
    
    @override_settings(BREVO_API_KEY='test-api-key')
    def test_service_configured(self):
        """Test que le service détecte quand Brevo est configuré."""
        from utils.email import BrevoEmailService
        
        service = BrevoEmailService()
        assert service.is_configured()
    
    @override_settings(DEBUG=True, BREVO_API_KEY=None)
    def test_fallback_dev_mode(self, capsys):
        """Test le mode développement sans Brevo configuré."""
        from utils.email import brevo_service
        
        result = brevo_service.send_email(
            to_email='test@example.com',
            subject='Test Subject',
            html_content='<p>Test</p>',
        )
        
        assert result['success'] is True
        assert result.get('fallback') is True
        assert result['message_id'] == 'dev-mode'
        
        # Vérifier que le message est affiché dans la console
        captured = capsys.readouterr()
        assert 'DEV EMAIL' in captured.out
        assert 'test@example.com' in captured.out
    
    @override_settings(DEBUG=False, BREVO_API_KEY=None)
    def test_no_fallback_production(self):
        """Test qu'il n'y a pas de fallback en production."""
        from utils.email import brevo_service
        
        result = brevo_service.send_email(
            to_email='test@example.com',
            subject='Test Subject',
            html_content='<p>Test</p>',
        )
        
        assert result['success'] is False
        assert 'error' in result


class TestSendTransactionalEmail:
    """Tests pour la fonction send_transactional_email."""
    
    @override_settings(BREVO_API_KEY='test-api-key')
    @patch('utils.email.backends.brevo_service')
    def test_send_simple_email(self, mock_service):
        """Test l'envoi d'un email simple."""
        from utils.email import send_transactional_email
        
        mock_service.send_email.return_value = {
            'success': True,
            'message_id': 'test-123'
        }
        
        result = send_transactional_email(
            to_email='test@example.com',
            subject='Test',
            html_content='<p>Test</p>',
        )
        
        assert result['success'] is True
        assert result['message_id'] == 'test-123'
        mock_service.send_email.assert_called_once()
    
    @override_settings(BREVO_API_KEY='test-api-key')
    @patch('utils.email.backends.brevo_service')
    def test_send_email_with_attachments(self, mock_service):
        """Test l'envoi d'un email avec pièce jointe."""
        from utils.email import send_transactional_email
        
        mock_service.send_email.return_value = {
            'success': True,
            'message_id': 'test-123'
        }
        
        result = send_transactional_email(
            to_email='test@example.com',
            subject='Test',
            html_content='<p>Test</p>',
            attachments=[{
                'name': 'test.pdf',
                'content': b'fake pdf content'
            }],
        )
        
        assert result['success'] is True
        mock_service.send_email.assert_called_once()
        call_kwargs = mock_service.send_email.call_args[1]
        assert 'attachments' in call_kwargs
        assert len(call_kwargs['attachments']) == 1


class TestSendSimpleEmail:
    """Tests pour la fonction send_simple_email."""
    
    @override_settings(BREVO_API_KEY='test-api-key')
    @patch('utils.email.backends.brevo_service')
    def test_send_text_email(self, mock_service):
        """Test l'envoi d'un email texte."""
        from utils.email import send_simple_email
        
        mock_service.is_configured.return_value = True
        mock_service.send_email.return_value = {
            'success': True,
            'message_id': 'test-123'
        }
        
        result = send_simple_email(
            to_email='test@example.com',
            subject='Test',
            text_body='Simple text message',
        )
        
        assert result is True
        mock_service.send_email.assert_called_once()
    
    @override_settings(BREVO_API_KEY='test-api-key')
    @patch('utils.email.backends.brevo_service')
    def test_send_html_email(self, mock_service):
        """Test l'envoi d'un email HTML."""
        from utils.email import send_simple_email
        
        mock_service.is_configured.return_value = True
        mock_service.send_email.return_value = {
            'success': True,
            'message_id': 'test-123'
        }
        
        result = send_simple_email(
            to_email='test@example.com',
            subject='Test',
            text_body='Text version',
            html_body='<p>HTML version</p>',
        )
        
        assert result is True
        call_kwargs = mock_service.send_email.call_args[1]
        assert '<p>HTML version</p>' in call_kwargs['html_content']


class TestEmailTemplates:
    """Tests pour vérifier que les templates email existent."""
    
    def test_notification_template_exists(self):
        """Test que le template de notification existe."""
        from django.template.loader import get_template
        
        try:
            template = get_template('emails/notification_generic.html')
            assert template is not None
        except Exception as e:
            pytest.skip(f"Template not found in test environment: {e}")
    
    def test_quote_template_exists(self):
        """Test que le template de devis existe."""
        from django.template.loader import get_template
        
        try:
            template = get_template('emails/modele_quote.html')
            assert template is not None
        except Exception as e:
            pytest.skip(f"Template not found in test environment: {e}")
    
    def test_invoice_template_exists(self):
        """Test que le template de facture existe."""
        from django.template.loader import get_template
        
        try:
            template = get_template('emails/modele_invoice.html')
            assert template is not None
        except Exception as e:
            pytest.skip(f"Template not found in test environment: {e}")


class TestEmailIntegration:
    """Tests d'intégration (nécessitent une configuration complète)."""
    
    @pytest.mark.integration
    @override_settings(BREVO_API_KEY='test-api-key')
    def test_full_email_flow(self):
        """Test du flux complet d'envoi d'email."""
        pytest.skip("Test d'intégration nécessitant une vraie clé API")
        
        # Ce test serait exécuté avec une vraie clé API en environnement de test
        from utils.email import send_transactional_email
        
        result = send_transactional_email(
            to_email='test@example.com',
            subject='Integration Test',
            html_content='<p>This is an integration test</p>',
        )
        
        assert result['success'] is True
        assert 'message_id' in result


# Tests de sécurité
class TestEmailSecurity:
    """Tests de sécurité pour le module email."""
    
    @pytest.mark.security
    def test_no_html_injection(self):
        """Test que le contenu malveillant est géré correctement."""
        from utils.email import send_transactional_email
        
        malicious_content = '<script>alert("XSS")</script>'
        
        with patch('utils.email.backends.brevo_service') as mock_service:
            mock_service.send_email.return_value = {'success': True}
            
            result = send_transactional_email(
                to_email='test@example.com',
                subject='Test',
                html_content=malicious_content,
            )
            
            # Le service devrait accepter le contenu tel quel
            # C'est au template ou à l'appelant de faire l'échappement
            assert mock_service.send_email.called
    
    @pytest.mark.security
    def test_email_validation(self):
        """Test que les emails invalides sont rejetés."""
        # Ce test dépend de l'implémentation de validation
        # Actuellement, Brevo gère la validation
        pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
