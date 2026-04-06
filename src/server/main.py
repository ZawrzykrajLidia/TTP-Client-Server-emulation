from common.logger import setup_logger

server_logger = setup_logger("SERVER", "../../logs/server.log")
server_logger.info("Starting server...")