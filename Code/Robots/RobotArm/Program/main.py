import mujoco
import mujoco.viewer
import numpy as np
import os

# Load the humanoid XML model
humanoid_model_path = os.path.join(mujoco.__path__[0], "/Users/simarsingh/Downloads/mujoco-3.2.5/model/humanoid/humanoid.xml")
model = mujoco.MjModel.from_xml_path(humanoid_model_path)

# Create a data object
data = mujoco.MjData(model)

# Set up the simulation viewer
with mujoco.viewer.launch_passive(model, data) as viewer:
    while True:
        # Step the simulation forward
        mujoco.mj_step(model, data)

        # Random control input (optional)
        data.ctrl[:] = np.random.uniform(-1, 1, size=model.nu)

        # Update the viewer
        viewer.sync()