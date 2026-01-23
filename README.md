# Ressources Trait d'Union

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Django Version](https://img.shields.io/badge/django-4.2%2B-green.svg)](https://www.djangoproject.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Package Django réutilisable et modulaire pour tous types de projets web.**

Un framework complet et extensible pour construire rapidement des applications CRM, CMS, ERP, e-commerce, et sites vitrines avec Django, HTMX, et Alpine.js.

## 🌟 Caractéristiques

- **🎯 Modulaire**: Importez uniquement les modules dont vous avez besoin
- **⚡ Performance**: Optimisé avec Redis, caching avancé et lazy loading
- **🔒 Sécurité**: Rate limiting, CSRF protection, audit logs, encryption
- **🌍 i18n**: Support multilingue intégré
- **📱 Responsive**: Templates HTMX et Alpine.js modernes
- **🔌 Intégrations**: Stripe, Cloudinary, Sentry, et plus
- **🚀 Production-ready**: Configuration Render, Docker, CI/CD
- **📊 Analytics**: Tracking, dashboards, et reporting intégrés
- **♿ Accessible**: Composants ARIA et conformité WCAG
- **🧪 Testable**: >80% de couverture de tests

## 📦 Installation

### Prérequis

- Python 3.10+
- PostgreSQL 14+
- Redis (pour caching et Celery)

### Installation via pip

```bash
pip install ressources-traitdunion
```

### Installation pour développement

```bash
# Cloner le repository
git clone https://github.com/beaudelaire1/Ressources_traitdunion.git
cd Ressources_traitdunion

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances de développement
pip install -r requirements/development.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos paramètres

# Installer les pre-commit hooks
pre-commit install
```

## 🚀 Quick Start

### 1. Configuration Django

Dans votre `settings.py`:

```python
INSTALLED_APPS = [
    # ... apps Django par défaut
    
    # Core
    'ressources_traitdunion.core',
    'ressources_traitdunion.auth',
    'ressources_traitdunion.components',
    
    # Modules métier (choisissez ce dont vous avez besoin)
    'ressources_traitdunion.cms',
    'ressources_traitdunion.crm',
    'ressources_traitdunion.ecommerce',
    
    # API
    'ressources_traitdunion.api.rest',
    
    # Intégrations
    'ressources_traitdunion.integrations.stripe',
    'ressources_traitdunion.integrations.cloudinary',
]
```

### 2. Utiliser les modèles de base

```python
from ressources_traitdunion.core.models import TimeStampedModel, SlugModel

class Article(TimeStampedModel, SlugModel):
    title = models.CharField(max_length=200)
    content = models.TextField()
    
    class Meta:
        ordering = ['-created_at']
```

### 3. Vues HTMX-ready

```python
from ressources_traitdunion.core.views import HTMXListView
from ressources_traitdunion.core.mixins import HTMXResponseMixin

class ArticleListView(HTMXResponseMixin, HTMXListView):
    model = Article
    template_name = 'articles/list.html'
    htmx_template_name = 'articles/partials/list.html'
    paginate_by = 20
```

### 4. Composants UI

```django
{% load components %}

{# Modal HTMX #}
{% include 'components/modals.html' with modal_id="edit-modal" %}

{# Table dynamique #}
{% include 'components/tables.html' with objects=articles %}

{# Notifications #}
{% include 'components/notifications.html' %}
```

## 📚 Modules Disponibles

### Core Django
- **models**: Modèles abstraits (TimeStampedModel, SoftDeleteModel, SlugModel)
- **views**: Vues génériques HTMX-ready
- **mixins**: AjaxFormMixin, HTMXResponseMixin, PermissionMixin
- **decorators**: Décorateurs personnalisés
- **managers**: Custom managers (SoftDeleteManager)

### Authentification
- Modèles User personnalisés
- OAuth2 (Google, Facebook, LinkedIn)
- Two-Factor Authentication (TOTP, SMS)
- Permissions et rôles avancés

### CMS
- Pages dynamiques avec blocks
- Galerie média
- Templates personnalisables
- Gestion de contenu

### CRM
- Contacts et Leads
- Pipeline de vente
- Suivi des interactions
- Rapports

### E-commerce
- Produits et catégories
- Panier session/DB
- Checkout avec Stripe
- Gestion des stocks

### API
- REST API avec DRF
- GraphQL avec Graphene
- Webhooks avec retry logic
- Versioning et pagination

### Intégrations
- **Stripe**: Paiements et abonnements
- **Cloudinary**: Upload et transformation d'images
- **Email**: Service Brevo (ex-Sendinblue) avec templates prédéfinis
- **Analytics**: Google Analytics, Mixpanel

## 🛠️ Développement

### Lancer les tests

```bash
# Tous les tests
pytest

# Tests spécifiques
pytest tests/core/
pytest -k "test_user"

# Avec couverture
pytest --cov=. --cov-report=html
```

### Linting et formatage

```bash
# Formatter le code
black .
isort .

# Linter
flake8 .
mypy .

# Ou utiliser tox
tox -e lint
```

### Lancer le serveur de développement

```bash
# Avec Django
python manage.py runserver

# Avec Celery (dans un autre terminal)
celery -A config worker -l info

# Avec Celery Beat
celery -A config beat -l info
```

## 📖 Documentation

- [Architecture complète](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Guide de contribution](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## 🤝 Contribution

Les contributions sont les bienvenues ! Veuillez consulter [CONTRIBUTING.md](CONTRIBUTING.md) pour les directives.

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🙏 Remerciements

- Django Software Foundation
- La communauté HTMX
- La communauté Alpine.js
- Tous les contributeurs

## 📞 Support

- 📧 Email: contact@traitdunion.com
- 🐛 Issues: [GitHub Issues](https://github.com/beaudelaire1/Ressources_traitdunion/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/beaudelaire1/Ressources_traitdunion/discussions)

---

Made with ❤️ by [Trait d'Union Studio](https://traitdunion.com) 
