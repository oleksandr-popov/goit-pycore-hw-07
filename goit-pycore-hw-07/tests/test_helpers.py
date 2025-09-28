
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from helpers import input_error
from exceptions import NoRecordError, InvalidPhoneNumberFormatError, InvalidBirthdayFormatError, NoPhoneError


# Helper functions to decorate
@input_error
def raise_no_record():
    raise NoRecordError()


@input_error
def raise_invalid_phone():
    raise InvalidPhoneNumberFormatError()


@input_error
def raise_invalid_birthday():
    raise InvalidBirthdayFormatError()


@input_error
def raise_no_phone():
    raise NoPhoneError()


@input_error
def raise_value_error():
    raise ValueError()


@input_error
def raise_key_error():
    raise KeyError()


@input_error
def raise_index_error():
    raise IndexError()


@input_error
def raise_unexpected():
    raise RuntimeError("unexpected")


@input_error
def return_ok():
    return "ok"


def test_input_error_decorator():
    assert (
        raise_no_record()
        == "No such user found. Make sure you enter name of existing contact. Run 'all' command to see all contacts you have."
    )
    assert (
        raise_invalid_phone()
        == "Invalid format of phone number. Make sure you enter number with exactly 10 symbols, and it contains only digits."
    )
    assert (
        raise_invalid_birthday()
        == "Invalid format of birtday. Make sure you use DD.MM.YYYY format."
    )
    assert (
        raise_no_phone()
        == "No such phone number found. Make sure you enter existing phone number, which was added to contact before."
    )
    assert raise_value_error().startswith("ValueError. ")
    assert raise_key_error().startswith("KeyError. ")
    assert raise_index_error().startswith("Index error. ")
    assert raise_unexpected().startswith("Unexpected error. ")
    assert return_ok() == "ok"
