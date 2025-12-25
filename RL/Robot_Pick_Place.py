import logging
import signal

import numpy as np
import gymnasium as gym
import gymnasium_robotics

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s %(levelname)s %(name)s: %(message)s"
)

logger = logging.getLogger("rl")
logger.info("Started")

gym.register_envs(gymnasium_robotics)

stop_requested = False


def _handle_sigint(_signum, _frame):
    global stop_requested
    stop_requested = True


signal.signal(signal.SIGINT, _handle_sigint)


class ScriptedPickAndPlacePolicy:
    def __init__(self):
        self.stage = "approach"
        self.lift_start_obj_z = None

    def reset(self):
        self.stage = "approach"
        self.lift_start_obj_z = None

    def __call__(self, observation):
        obs = observation["observation"]
        grip_pos = obs[0:3]
        obj_pos = observation["achieved_goal"]
        goal_pos = observation["desired_goal"]

        hover_offset = np.array([0.0, 0.0, 0.10])
        lift_offset = np.array([0.0, 0.0, 0.15])

        if self.stage == "approach":
            logger.info("Robot -> Approach - Gripper -> Open")
            target = obj_pos + hover_offset
            gripper = 1.0
            if np.linalg.norm(grip_pos - target) < 0.05:
                self.stage = "grasp"
        elif self.stage == "grasp":
            logger.info("Robot -> Grasp - Gripper -> Open")
            target = obj_pos
            gripper = 1.0
            if np.linalg.norm(grip_pos - target) < 0.02:
                self.stage = "lift"
                self.lift_start_obj_z = obj_pos[2]
                gripper = -1
        elif self.stage == "lift":
            logger.info("Robot -> Lift - Gripper -> Close")
            if self.lift_start_obj_z is None:
                self.lift_start_obj_z = obj_pos[2]
            obj_offset_pass_limit = self.lift_start_obj_z + 0.10
            target = obj_pos + lift_offset
            gripper = -1.0
            if grip_pos[2] > obj_offset_pass_limit:
                self.stage = "move_to_target"
        elif self.stage == "move_to_target":
            logger.info("Robot -> Move To Target - Gripper -> Close")
            target = goal_pos + hover_offset
            gripper = -1.0
            if np.linalg.norm(grip_pos - target) < 0.05:
                self.stage = "release"
        elif self.stage == "release":
            logger.info("Robot -> Release - Gripper -> Open")
            target = goal_pos
            gripper = 1.0
        else:
            target = grip_pos
            gripper = 1.0

        pos_action = np.clip((target - grip_pos) * 6.0, -1.0, 1.0)
        return np.concatenate([pos_action, [gripper]])

env = gym.make("FetchPickAndPlace-v4", render_mode="human")
policy = ScriptedPickAndPlacePolicy()
observation, info = env.reset(seed=42)
max_step = 20000
try:
    for _ in range(max_step):
        action = policy(observation)
        observation, reward, terminated, truncated, info = env.step(action)

        if terminated or truncated:
            observation, info = env.reset()
            policy.reset()
        if stop_requested:
            logger.info("Stop requested, closing.")
            break
except KeyboardInterrupt:
    logger.info("Keyboard interrupt, closing.")
finally:            
    env.close()
