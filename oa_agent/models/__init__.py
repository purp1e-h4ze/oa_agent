from importlib import import_module

def get_model(intent: str):
    try:
        return import_module(f"oa_agent.models.{intent}")
    except ModuleNotFoundError:
        raise ValueError(f"No model found for intent: {intent}")