import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import AndSubstitution, LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    image_topic_name = LaunchConfiguration('image_topic_name')
    weight_file = LaunchConfiguration('weight_file')
    weights_path = LaunchConfiguration('weights_path')
    auto_configure_2d = LaunchConfiguration('auto_configure_2d')
    auto_activate_2d = LaunchConfiguration('auto_activate_2d')
    auto_configure_3d = LaunchConfiguration('auto_configure_3d')
    auto_activate_3d = LaunchConfiguration('auto_activate_3d')
    image_show = LaunchConfiguration('image_show')
    threshold = LaunchConfiguration('threshold')
    prompt_text = LaunchConfiguration('prompt_text')
    inference_hz = LaunchConfiguration('inference_hz')
    half = LaunchConfiguration('half')
    publish_mask = LaunchConfiguration('publish_mask')
    publish_mask_pixels = LaunchConfiguration('publish_mask_pixels')
    publish_mask_image = LaunchConfiguration('publish_mask_image')
    image_reliability = LaunchConfiguration('image_reliability')
    device = LaunchConfiguration('device')
    namespace = LaunchConfiguration('namespace')
    node_name = LaunchConfiguration('node_name')
    bbox_to_3d_params_file = LaunchConfiguration('bbox_to_3d_params_file')
    mask_to_3d_params_file = LaunchConfiguration('mask_to_3d_params_file')
    use_bbox_to_3d = LaunchConfiguration('use_bbox_to_3d')
    use_mask_to_3d = LaunchConfiguration('use_mask_to_3d')

    launch_args = [
        DeclareLaunchArgument(
            'namespace',
            default_value='',
            description='Namespace for the nodes',
        ),
        DeclareLaunchArgument(
            'node_name',
            default_value='sam3_node',
            description='Name of the SAM3 node',
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation clock.',
        ),
        DeclareLaunchArgument(
            'image_topic_name',
            description='ROS Topic Name of sensor_msgs/msg/Image message. (sensor_msgs/msg/Image)',
            default_value='camera/color/image_raw',              # realsense
            # default_value="rgb/image_raw",                       ## azure_kinect
            # default_value="camera/color/image_raw",              ## orbbec_series
            # default_value="camera/rgb/image_raw",                ## xtion
        ),
        DeclareLaunchArgument(
            'positioning_detection_mode_object',
            description='Select the 3D Pose Detection mode. '
                        "Choose of ['point_cloud', 'fast_point', 'depth_image']",
            default_value='point_cloud',
        ),
        DeclareLaunchArgument(
            'weight_file',
            default_value='sam3.pt',
            # default_value="sam3.1_multiplex.pt",
            description='Weight file name',
        ),
        DeclareLaunchArgument(
            'weights_path',
            default_value=os.path.join(get_package_share_directory('sam3_ros'), 'weights'),
            description='Directory path where weight files are stored',
        ),
        DeclareLaunchArgument(
            'auto_configure_2d',
            default_value='true',
            description='Whether to configure the SAM3 lifecycle node on startup',
        ),
        DeclareLaunchArgument(
            'auto_activate_2d',
            default_value='true',
            description='Whether to activate the SAM3 lifecycle node on startup',
        ),
        DeclareLaunchArgument(
            'auto_configure_3d',
            default_value='false',
            description='Whether to configure the Image to Position lifecycle node on startup',
        ),
        DeclareLaunchArgument(
            'auto_activate_3d',
            default_value='false',
            description='Whether to activate the Image to Position lifecycle node on startup',
        ),
        DeclareLaunchArgument(
            'image_show',
            default_value='false',
            description='Flag to show image with predictions',
        ),
        DeclareLaunchArgument(
            'threshold',
            default_value='0.75',
            description='Minimum probability of a detection to be published',
        ),
        DeclareLaunchArgument(
            'prompt_text',
            default_value="['chair']",
            # default_value="['object on the table']",
            # default_value="['metal cup', 'banana', 'pen', 'paper cup', 'headphone', 'dice',
            #                 'pringles potato chips', 'game controller']",
            # default_value="['red object']",
            description='Text prompt list for SAM3',
        ),
        DeclareLaunchArgument(
            'inference_hz',
            default_value='10.0',
            description='SAM3 inference rate in Hz (process latest frame by timer)',
        ),
        DeclareLaunchArgument(
            'half',
            default_value='true',
            description='Use FP16 inference (only enable if CUDA is available)',
        ),
        DeclareLaunchArgument(
            'publish_mask',
            default_value='false',
            description='Publish object_masks topic (DetectMaskArray)',
        ),
        DeclareLaunchArgument(
            'publish_mask_pixels',
            default_value='false',
            description='Publish mask coordinates (pixel_x/pixel_y)',
        ),
        DeclareLaunchArgument(
            'publish_mask_image',
            default_value='false',
            description='Publish mask image field in DetectMask',
        ),
        DeclareLaunchArgument(
            'bbox_to_3d_params_file',
            default_value=os.path.join(
                get_package_share_directory('image_to_position'),
                'config',
                'bbox_to_3d.yaml',
            ),
            description='Parameter file path for bbox_to_3d',
        ),
        DeclareLaunchArgument(
            'mask_to_3d_params_file',
            default_value=os.path.join(
                get_package_share_directory('image_to_position'),
                'config',
                'mask_to_3d.yaml',
            ),
            description='Parameter file path for mask_to_3d',
        ),
        DeclareLaunchArgument(
            'use_bbox_to_3d',
            default_value='false',
            description='Whether to launch bbox_to_3d',
        ),
        DeclareLaunchArgument(
            'use_mask_to_3d',
            default_value='false',
            description='Whether to launch mask_to_3d (requires publish_mask to be True)',
        ),
        DeclareLaunchArgument(
            'image_reliability',
            default_value='best_effort',
            description='QoS reliability for the image subscription: '
                        "'best_effort', 'reliable', 'system_default', 'best_available', "
                        "or 'unknown'",
        ),
        DeclareLaunchArgument(
            'device',
            default_value='cuda',
            description="Inference device: 'cuda', 'cpu', or 'cuda:0'",
        ),
    ]

    sam3_node_cmd = Node(
        package='sam3_ros',
        executable='sam3_node',
        name=node_name,
        namespace=namespace,
        parameters=[
            {
                'weight_file': weight_file,
                'weights_path': weights_path,
                'auto_configure': auto_configure_2d,
                'auto_activate': auto_activate_2d,
                'image_topic_name': image_topic_name,
                'threshold': threshold,
                'half': half,
                'image_show': image_show,
                'prompt_text': prompt_text,
                'inference_hz': inference_hz,
                'publish_mask': publish_mask,
                'publish_mask_pixels': publish_mask_pixels,
                'publish_mask_image': publish_mask_image,
                'image_reliability': image_reliability,
                'device': device,
                'use_sim_time': use_sim_time,
            },
        ],
        output='screen'
    )

    bbox_to_3d_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('image_to_position'),
                'launch',
                'bbox_to_3d.launch.py',
            )
        ),
        launch_arguments={
            'namespace': namespace,
            'params_file': bbox_to_3d_params_file,
            'auto_configure_3d': auto_configure_3d,
            'auto_activate_3d': auto_activate_3d,
        }.items(),
        condition=IfCondition(use_bbox_to_3d),
    )

    mask_to_3d_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('image_to_position'),
                'launch',
                'mask_to_3d.launch.py',
            )
        ),
        launch_arguments={
            'namespace': namespace,
            'params_file': mask_to_3d_params_file,
            'auto_configure_3d': auto_configure_3d,
            'auto_activate_3d': auto_activate_3d,
        }.items(),
        condition=IfCondition(AndSubstitution(publish_mask, use_mask_to_3d)),
    )

    return LaunchDescription(
        launch_args + [
            sam3_node_cmd,
            bbox_to_3d_cmd,
            mask_to_3d_cmd,
        ]
    )
