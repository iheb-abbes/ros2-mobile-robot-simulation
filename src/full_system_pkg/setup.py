import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'full_system_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        #Install marker file
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),

         #Install package.xml   
        ('share/' + package_name, ['package.xml']),

        #Install LAunch Files
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*launch.py'))),
        (os.path.join('share', package_name, 'urdf'), glob(os.path.join('urdf', '*.urdf'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'publisher = full_system_pkg.publisher_node:main',
            'subscriber = full_system_pkg.subscriber_node:main',
            'server = full_system_pkg.server_node:main',
        ],
    },
)
