"""Setup configuration for extended-client package."""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='extended-client',
    version='1.0.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='Python client for Extended DEX perpetual trading API',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/extended-client',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Libraries :: Python Modules',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    python_requires='>=3.9',
    install_requires=[
        'httpx>=0.27.0',
        'websockets>=12.0',
    ],
    extras_require={
        'dev': [
            'pytest>=8.0.0',
            'pytest-asyncio>=0.23.0',
            'black>=24.0.0',
            'mypy>=1.8.0',
        ],
    },
)
