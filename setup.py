from setuptools import find_packages, setup
# To use a consistent encoding
from codecs import open
from os import path

# The directory containing this file
HERE = path.abspath(path.dirname(__file__))

# Get the long description from the README file
with open(path.join(HERE, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='ship',
    packages=find_packages(include=['lib']),
    version='0.1.0',
    description='ship buoyancy',
    long_description=long_description,
    long_description_content_type="text/markdown",
    author='RSP',
    license='MIT',
    install_requires=["numpy"],
    setup_requires=[],
    tests_require=[],
    test_suite='tests'
)