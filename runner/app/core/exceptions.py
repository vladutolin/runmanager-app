
class AppException(Exception):
    pass


class AlreadyExistsError(AppException):
    pass


class InvalidCredentialsError(AppException):
    pass


class NotFoundError(AppException):
    pass


class ForbiddenError(AppException):
    pass


class BadRequestError(AppException):
    pass