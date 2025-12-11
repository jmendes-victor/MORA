"""
Setup script for MORA Multi-Agent System
Run: pip install -e .
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="mora-system",
    version="0.1.0",
    author="Seu Nome / Seu Grupo",
    author_email="seu@email.com",
    description="MORA: Multi-Agent System with OWL 2 DL Ontology and RAG for TB Surveillance",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/seu-usuario/mora-system",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "mora=demo.cli_interface:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX",
        "Topic :: Scientific/Engineering :: Medical Science Apps",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    keywords="ontology OWL multiagent RAG tuberculosis semantic-web",
)
