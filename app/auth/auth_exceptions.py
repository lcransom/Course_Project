# Authors: Levi Ransom, Roger Major, Rithik Saini

class AuthError(Exception):
    pass


class InvalidCredentialsError(AuthError):
    pass


class DuplicateAccountError(AuthError):
    pass


class AccountInputError(AuthError):
    pass


class AccessDeniedError(AuthError):
    pass


class AuthDataError(AuthError):
    pass
