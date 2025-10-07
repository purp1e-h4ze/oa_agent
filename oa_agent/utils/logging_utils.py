import logging, sys

def setup_logger():
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        '{"time":"%(asctime)s","level":"%(levelname)s","message":"%(message)s"}'
    )
    handler.setFormatter(formatter)
    logger = logging.getLogger("oa_agent")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger