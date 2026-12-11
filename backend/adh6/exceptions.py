class UserInputError(ValueError):
    """
    Type of error thrown when the user input is responsible for the failure of the flow.
    """


class UndecalredVariableInTemplate(UserInputError):
    def __init__(self, undefined_variables: set[str]):
        super().__init__(f"There are {undefined_variables} undefined variables in template")


# INVALID ERRORS.
class ValidationError(UserInputError):
    """
    Type of error thrown when we are provided with data that fails the validation.
    """


class UpdateImpossible(ValidationError):
    def __init__(self, obj: str, msg: str):
        super().__init__(f"{obj} cannot be updated: {msg}")


class MissingRequiredField(ValidationError):
    def __init__(self, msg: object):
        super().__init__(f"{msg} is missing")


class InvalidIPv4(ValidationError):
    def __init__(self, v: object):
        super().__init__(f'"{v}" is not a valid IPv4 address')


class InvalidMACAddress(ValidationError):
    def __init__(self, v: object):
        super().__init__(f'"{v}" is not a valid MAC address')


class MiniRouterNumberReserved(ValidationError):
    def __init__(self, number: int):
        super().__init__(f"mini_router number {number} is reserved for the router, rezoroutix")


class InvalidLoanDates(ValidationError):
    def __init__(self):
        super().__init__("returnedAt cannot be before startedAt")


class InvalidMembershipDuration(ValidationError):
    def __init__(self, v: object):
        super().__init__(f'"{v}" is not a valid membership duration')


class IntMustBePositive(ValidationError):
    def __init__(self, msg: object):
        super().__init__(f"{msg} must be positive")


class MemberTransactionAmountMustBeGreaterThan(ValidationError):
    def __init__(self, msg: object):
        super().__init__(f"Amount {msg} for the member transaction must be greater than 900 cents")


class NoPriceAssignedToThatDuration(ValidationError):
    def __init__(self, duration: object):
        super().__init__(f"there is no price assigned to that duration ({duration} mounths)")


class InvalidCharterID(ValidationError):
    def __init__(self, v: object):
        super().__init__(f'"{v}" is not a valid charter id')


class CharterAlreadySigned(ValidationError):
    def __init__(self, v: object):
        super().__init__(f'"{v}" charter has already be signed')


class CharterNotSigned(ValidationError):
    def __init__(self, v: object):
        super().__init__(f'"{v}" charter not signed yet')


class WifiOnlyRestrictionError(ValidationError):
    def __init__(self, msg: str = "wifi-only accounts are restricted"):
        super().__init__(msg)


# NOT FOUND ERROR.
class NotFoundError(UserInputError):
    """
    Error thrown when something is not found.
    """

    def __init__(self, what: str, v: object | None = None):
        err_msg = what + " " + str(v) + " was not found"
        super().__init__(err_msg)


class AccountNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("account", v)


class MemberNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("member", v)


class MembershipNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("membership", v)


class TransactionNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("transaction", v)


class DeviceNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("device", v)


class RoomNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("room", v)


class SwitchNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        v = v or "?"
        super().__init__("switch", f"id={v}")


class PortNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        v = v or "?"
        super().__init__("port", f"id={v}")


class VLANNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        v = v or "?"
        super().__init__("VLAN", f"id={v}")


class MiniRouterNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("mini_router", v)


class MiniRouterLoanNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("mini_router_loan", v)


class PaymentMethodNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("payment_method", v)


class AccountTypeNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("account_type", v)


class ProductNotFoundError(NotFoundError):
    def __init__(self, v: object | None = None):
        super().__init__("product", v)


class NoSubnetAvailable(NotFoundError):
    def __init__(self, device_type: str):
        super().__init__(f"No subnet are avaialble for {device_type} devices")


class TemplateNotFoundError(NotFoundError):
    def __init__(self, template_name: str):
        super().__init__(f"Template with name {template_name} not found")


# ALREADY EXIST ERRORS.
class AlreadyExistsError(UserInputError):
    """
    Error thrown when the user tries to create something that already exists.
    """

    def __init__(self, what: str):
        super().__init__(f"{what} already exists")


class MemberAlreadyExist(AlreadyExistsError):
    def __init__(self, what: str = "member"):
        super().__init__(what)


class MembershipAlreadyExist(AlreadyExistsError):
    def __init__(self, what: str = "membership"):
        super().__init__(what)


class RoomAlreadyExists(AlreadyExistsError):
    def __init__(self, what: str = "room"):
        super().__init__(what)


class DeviceAlreadyExists(AlreadyExistsError):
    def __init__(self, what: str = "device"):
        super().__init__(what)


class MiniRouterAlreadyExists(AlreadyExistsError):
    def __init__(self, field: str, value: str):
        super().__init__(f"mini_router with {field} {value}")


class PortAlreadyExists(AlreadyExistsError):
    def __init__(self, switch_id: int, oid: str):
        super().__init__(f"Port {oid} on switch {switch_id}")


class PortAssignmentConflict(UserInputError):
    def __init__(self):
        super().__init__("The port's room assignment has changed. Reload before confirming the transfer.")


class MembershipPending(AlreadyExistsError):
    def __init__(self, what: str = "membership"):
        super().__init__("membership " + what + " is not finished")

    # OTHER KIND OF ERRORS.


class MiniRouterAlreadyLoaned(UserInputError):
    def __init__(self, mini_router_id: int):
        super().__init__(f"mini_router {mini_router_id} already has a loan in progress")


class MiniRouterDeletionBlocked(UserInputError):
    def __init__(self, mini_router_id: int):
        super().__init__(f"mini_router {mini_router_id} has a loan in progress or a deposit still held")


class DevicesLimitReached(UserInputError):
    def __init__(self):
        super().__init__("maximum number of devices reached")


class UnknownPaymentMethod(UserInputError):
    pass  # pragma: no cover


class MembershipStatusNotAllowed(ValidationError):
    def __init__(self, msg: object, msg_2: object):
        super().__init__(f"{msg} not allowed: {msg_2}")


class IPAssignError(ValidationError):
    pass


class NoMoreIPAvailableException(IPAssignError):
    def __init__(self, subnet: str) -> None:
        super().__init__(f"No more ips availables: {subnet}")


class NoNetworkToAllocateFromError(IPAssignError):
    pass


class IPAlreadyAssignedError(IPAssignError):
    def __init__(self) -> None:
        super().__init__("An IP address was assigned to another device at the same time")


class BadSubnetError(IPAssignError):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class LogFetchError(RuntimeError):
    """The external log service could not answer the request."""

    def __init__(self, message: str = "Log service temporarily unavailable") -> None:
        super().__init__(message)


class NetworkManagerReadError(RuntimeError):
    """
    Thrown whenever a network manager fails to read values from a remote device
    """


class UnauthorizedError(PermissionError):
    def __init__(self, msg: str = "Unauthorized"):
        super().__init__(msg)


class UnauthenticatedError(PermissionError):
    def __init__(self, msg: str = "Authentication required."):
        super().__init__(msg)
