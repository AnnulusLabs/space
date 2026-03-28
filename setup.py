from setuptools import find_packages, setup


setup(
    name="space",
    version="0.1.0",
    description="Starter catalog for space and astronomy data sources.",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    include_package_data=True,
)
