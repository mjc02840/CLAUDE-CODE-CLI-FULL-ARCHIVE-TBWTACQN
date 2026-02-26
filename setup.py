from setuptools import setup, find_packages

setup(
    name="claude-archive-tbwtacqn",
    version="1.0.0",
    description="The Best Way To Ask Claude Questions Now - Conversation archiving and search system",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="aaa",
    author_email="aaa@t630",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "click==8.1.7",
        "typer==0.9.0",
        "rich==13.7.0",
        "sqlalchemy==2.0.23",
        "pydantic==2.5.0",
        "python-dateutil==2.8.2",
    ],
    extras_require={
        "dev": [
            "pytest==7.4.3",
            "pytest-cov==4.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "claude-archive=claude_archive.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
