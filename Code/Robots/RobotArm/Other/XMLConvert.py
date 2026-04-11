import xml.etree.ElementTree as ET

# Load the input XML
input_file = 'RobotArm.xml'  # Replace with your file path
output_file = 'output_mujoco.xml'

# Parse the input XML
tree = ET.parse(input_file)
root = tree.getroot()

# Create a new MJCF XML structure
mjcf_root = ET.Element("mujoco", model="robots_model")
compiler = ET.SubElement(mjcf_root, "compiler", angle="degree", coordinate="local")
option = ET.SubElement(mjcf_root, "option", timestep="0.01")

# Add worldbody to MJCF
worldbody = ET.SubElement(mjcf_root, "worldbody")

# Iterate through each robot and create corresponding MJCF bodies
for robot in root.findall('robot'):
    robot_id = robot.get('id')
    nickname = robot.find('nick-name').text
    dimensions = {dim.get('type'): float(dim.get('value')) for dim in robot.find('dimensions')}

    # Create a base body for the robot
    body = ET.SubElement(worldbody, "body", name=robot_id, pos="0 0 0")

    # Add a geom for the robot's base
    size = f"{dimensions.get('length', 1)/200} {dimensions.get('width', 1)/200} {dimensions.get('height', 1)/200}"
    geom = ET.SubElement(body, "geom", type="box", size=size, rgba="0.8 0.8 0.8 1", name=f"{robot_id}_base")

    # Optionally, add other components like legs, arms, etc.
    components = robot.find("components")
    if components is not None:
        for component_name, count in components.items():
            for i in range(int(count.text)):
                ET.SubElement(
                    body,
                    "body",
                    name=f"{robot_id}_{component_name}_{i+1}",
                    pos="0 0 0",
                )

# Write the output MJCF XML
tree = ET.ElementTree(mjcf_root)
tree.write(output_file, encoding="utf-8", xml_declaration=True)

print(f"Successfully created MJCF file: {output_file}")