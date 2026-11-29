from enum import Enum


class UserRole(str, Enum):
    MANAGER = "manager"
    EMPLOYEE = "employee"
