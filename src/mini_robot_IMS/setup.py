from setuptools import setup

package_name = 'mini_robot_IMS'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='pi',
    maintainer_email='pi@todo.todo',
    description='Mini robot IMS',
    license='TODO',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'joy_to_cmd_vel = mini_robot_IMS.joy_to_cmd_vel:main',
            'cmd_vel_to_pwm = mini_robot_IMS.cmd_vel_to_pwm:main',
            'relay_control = mini_robot_IMS.relay_control:main',
            'hoverboard_encoder = mini_robot_IMS.hoverboard_encoder:main',
            'hoverboard_odom = mini_robot_IMS.hoverboard_odom:main',
        ],
    },
)

