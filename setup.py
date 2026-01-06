from setuptools import setup, find_packages
import os

setup(
    name="cosmic-lang",
    version="0.1.0",
    author="DAOUDA Abdoul Anzize",
    author_email="nexusstudio100@gmail.com",
    description="🌌 COSMIC Language - Python-syntax language with high-performance Go backend",
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    packages=find_packages(),
    install_requires=['numpy'],
    include_package_data=True,
    package_data={"cosmic": ["go_engine/cosmic-engine"]},
    python_requires='>=3.8',
)