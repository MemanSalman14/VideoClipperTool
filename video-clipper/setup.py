from setuptools import setup, find_packages

setup(
    name='video-clipper',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='An automated video clipping system that processes transcripts and utilizes LLM for summarization.',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'requests',
        'pydub',
        'ffmpeg-python',
        'PyYAML',
        'openai',  # or any other LLM library you plan to use
    ],
    entry_points={
        'console_scripts': [
            'video-clipper=main:main',  # Adjust according to your main function
        ],
    },
)