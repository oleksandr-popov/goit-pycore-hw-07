
import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from entities import Field, Name, Phone, Birthday, Record, AddressBook
from exceptions import NoRecordError, InvalidPhoneNumberFormatError, InvalidBirthdayFormatError
from datetime import date


def test_field_str_and_repr():
    f = Field("test")
    assert str(f) == "test"
    assert repr(f) == "test"


def test_name_valid_and_empty():
    n = Name("Alice")
    assert n.value == "Alice"
    with pytest.raises(ValueError):
        Name("")


def test_phone_valid_and_invalid():
    p = Phone("0123456789")
    assert p.value == "0123456789"
    with pytest.raises(InvalidPhoneNumberFormatError):
        Phone("12345")
    with pytest.raises(InvalidPhoneNumberFormatError):
        Phone("abcdefghij")


def test_birthday_valid_and_invalid():
    b = Birthday("28.09.2025")
    assert isinstance(b.value, date)
    assert str(b) == "28.09.2025"
    with pytest.raises(InvalidBirthdayFormatError):
        Birthday("2025-09-28")


def test_record_add_edit_remove_phone():
    r = Record("Bob")
    r.add_phone("0123456789")
    assert len(r.phones) == 1
    assert r.phones[0].value == "0123456789"
    # Edit phone
    r.edit_phone("0123456789", "9876543210")
    assert r.phones[0].value == "9876543210"
    # Remove phone
    r.remove_phone("9876543210")
    assert len(r.phones) == 0
    # Remove non-existent phone
    with pytest.raises(ValueError):
        r.remove_phone("0000000000")


def test_record_find_phone():
    r = Record("Carol")
    r.add_phone("0123456789")
    found = r.find_phone("0123456789")
    assert found.value == "0123456789"
    assert r.find_phone("0000000000") is None


def test_record_add_birthday():
    r = Record("Dan")
    r.add_birthday("01.01.2000")
    assert r.birthday.value == date(2000, 1, 1)


def test_addressbook_add_find_delete():
    ab = AddressBook()
    rec = Record("Eve")
    ab.add_record(rec)
    assert ab.find("Eve") == rec
    ab.delete("Eve")
    with pytest.raises(NoRecordError):
        ab.find("Eve")


def test_addressbook_all_records_and_find_phones():
    ab = AddressBook()
    rec = Record("Frank")
    rec.add_phone("0123456789")
    ab.add_record(rec)
    assert ab.all_records() == [rec]
    assert ab.find_phones("Frank")[0].value == "0123456789"


def test_addressbook_get_upcoming_birthdays():
    ab = AddressBook()
    # Birthday in 3 days from today (today is 28.09.2025)
    rec = Record("Grace")
    rec.add_birthday("01.10.2000")
    ab.add_record(rec)
    upcoming = ab.get_upcoming_birthdays()
    assert len(upcoming) == 1
    assert upcoming[0]["user"].name.value == "Grace"
