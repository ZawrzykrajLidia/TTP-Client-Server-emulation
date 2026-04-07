import logging
import os

def setup_logger(name: str, log_file: str):
    """!
    @brief Sets up a logger with the specified name and log file.

    Creates a logger that writes log messages to both a file and the console. 
    The log messages include timestamps, logger name, log level, 
    and the message content.
    @param name The name of the logger.
    @param log_file The file path where log messages will be saved.
    @return A configured logger instance.
    """
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger