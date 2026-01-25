from setuptools import setup, find_packages

setup(
    name='facelooker',
    version='0.2.1',
    packages=find_packages(),
    install_requires=[
        'opencv-python',
        'mediapipe',
        'numpy'
    ],
    author='Abdiel Souza',
    author_email='abdielcsouza@gmail.com',
    description='A library for real-time face capture, movement detection, and position recognition.',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    url='https://github.com/abdielsouza/facelooker',
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.10',
)