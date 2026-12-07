class LlamaCppException(Exception):
    pass


class LlamaCppNotConnectedException(LlamaCppException):
    """Raise when client connection was not initialized"""


class LlamaCppNoModelException(LlamaCppException):
    """No model selected"""
