from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    
    return LaunchDescription([
        # Transform statique entre base_link et laser
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser',
            arguments=['0.0', '0.0', '0.15', '0', '0', '0', 'base_link', 'laser']
            # Format: x y z yaw pitch roll parent_frame child_frame
            # IMPORTANT : À ADAPTER selon votre montage !
            # x : distance avant/arrière depuis centre robot (+ = vers l'avant)
            # y : distance gauche/droite (+ = vers la gauche)
            # z : hauteur du LiDAR
        )
    ])
