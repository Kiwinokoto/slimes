from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_env: str = "local"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    data_dir: str = "/data"
    sqlite_path: str = "/data/experiment.sqlite"
    parquet_dir: str = "/data/parquet"

    experiment_autorun: int = 1
    checkpoint_every_steps: int = 2000
    population_size: int = 24
    world_w: int = 64
    world_h: int = 40
    max_steps_per_episode: int = 600

    stream_hz: int = 15

    class Config:
        env_file = ".env"

settings = Settings()
