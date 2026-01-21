"""
Ressources Trait d'Union - Package Django réutilisable
"""
from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ressources-traitdunion",
    version="0.1.0",
    author="Trait d'Union Studio",
    author_email="contact@traitdunion.com",
    description="Package Django réutilisable pour projets CRM, CMS, ERP, e-commerce",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/beaudelaire1/Ressources_traitdunion",
    packages=find_packages(exclude=["tests", "tests.*", "docs"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Framework :: Django",
        "Framework :: Django :: 4.2",
        "Framework :: Django :: 5.0",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.10",
    install_requires=[
        "Django>=4.2,<5.0",
        "python-decouple>=3.8",
        "psycopg2-binary>=2.9.9",
        "pillow>=10.1.0",
        "djangorestframework>=3.14.0",
        "django-filter>=23.5",
        "django-cors-headers>=4.3.1",
        "redis>=5.0.1",
        "celery>=5.3.4",
        "stripe>=7.8.0",
        "cloudinary>=1.36.0",
    ],
    extras_require={
        "dev": [
            "django-debug-toolbar>=4.2.0",
            "black>=23.12.1",
            "flake8>=7.0.0",
            "isort>=5.13.2",
            "mypy>=1.8.0",
            "pre-commit>=3.6.0",
        ],
        "test": [
            "pytest>=7.4.3",
            "pytest-django>=4.7.0",
            "pytest-cov>=4.1.0",
            "factory-boy>=3.3.0",
            "faker>=22.0.0",
        ],
        "prod": [
            "gunicorn>=21.2.0",
            "whitenoise>=6.6.0",
            "sentry-sdk>=1.39.1",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
