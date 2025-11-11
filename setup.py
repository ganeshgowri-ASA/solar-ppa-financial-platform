"""Setup configuration for Solar PPA Financial Platform."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="solar-ppa-financial-platform",
    version="1.0.0",
    author="Solar PPA Team",
    description="Comprehensive Solar PPA Financial Modeling Platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "streamlit>=1.31.0",
        "pandas>=2.1.0",
        "numpy>=1.24.0",
        "pvlib>=0.10.0",
        "folium>=0.15.0",
        "plotly>=5.18.0",
        "sqlalchemy>=2.0.0",
    ],
)
