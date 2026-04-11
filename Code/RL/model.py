import gymnasium as gym
import gymnasium_robotics
from stable_baselines3 import SAC
from stable_baselines3.common.env_util import make_vec_env

gym.register_envs(gymnasium_robotics)

ENV_ID = "FetchPickAndPlaceDense-v4"  # if this fails, see the listing snippet below

# No rendering during training (rendering makes it much slower)
env = make_vec_env(ENV_ID, n_envs=4)

model = SAC(
    policy="MultiInputPolicy",
    env=env,
    verbose=1,
    tensorboard_log="./tb/"
)

model.learn(total_timesteps=1_000_000)
model.save("sac_fetch_pnp_dense")

# Test (single env + human render)
test_env = gym.make(ENV_ID, render_mode="human")
obs, info = test_env.reset()

while True:
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = test_env.step(action)
    if terminated or truncated:
        obs, info = test_env.reset()
