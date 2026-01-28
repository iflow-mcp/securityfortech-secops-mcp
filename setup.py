from setuptools import setup, find_packages

setup(
    name="iflow-mcp_securityfortech_secops-mcp",
    version="1.0.0",
    description="A comprehensive security operations platform that integrates multiple security tools into a unified interface",
    packages=find_packages(),
    install_requires=[
        "mcp>=1.6.0",
        "requests>=2.32.0",
        "httpx>=0.28.0",
    ],
    entry_points={
        "console_scripts": [
            "secops-mcp=main:main",
        ],
    },
)