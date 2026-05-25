from setuptools import setup, find_packages

setup(
    name="mimo-agentflow",
    version="1.0.0",
    description="Multi-Agent Collaborative Intelligence Platform powered by Xiaomi MiMo",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "requests>=2.31.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "ui": ["streamlit>=1.28.0"],
        "dev": ["pytest>=7.0"],
    },
    entry_points={
        "console_scripts": [
            "mimo-agentflow=mimo_agentflow.ui.streamlit_app:main",
        ],
    },
)
