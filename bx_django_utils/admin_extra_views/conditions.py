from typing import cast

from django.contrib.auth.models import AbstractBaseUser, AbstractUser, AnonymousUser
from django.http import HttpRequest


def only_staff_user(request: HttpRequest) -> bool:
    """
    Pass only active staff users. The default condition for all admin extra views.
    """
    user: AnonymousUser | AbstractBaseUser = request.user
    if not user.is_authenticated:
        return False
    # We now know the user is not Anonymous
    user = cast(AbstractUser, user)

    if not user.is_active:
        return False

    return user.is_staff
