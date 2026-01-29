#!/usr/bin/env python3
"""
Code Reuse Finder - Setup Script
"""
from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='code-reuse-finder',
    version='1.0.0',
    description='Find duplicate code patterns across repositories',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Gabe',
    url='https://github.com/gabubu-repos/code-reuse-finder',
    py_modules=['cli', 'analyzer', 'code_parser', 'similarity', 'reporter'],
    install_requires=[
        'click>=8.0.0',
        'jinja2>=3.0.0',
        'pathspec>=0.11.0',
        'colorama>=0.4.6',
        'rich>=13.0.0',
    ],
    entry_points={
        'console_scripts': [
            'code-reuse=cli:cli',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Code Generators',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    python_requires='>=3.8',
)
