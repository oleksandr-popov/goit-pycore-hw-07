from collections import UserDict
from datetime import datetime, date, timedelta
from exceptions import (
    NoRecordError,
    InvalidPhoneNumberFormatError,
    InvalidBirthdayFormatError,
    NoPhoneError,
)

PHONE_LENGTH = 10
# Keys
USER_KEY = "user"
BIRTHDAY_KEY = "birthday"
CONGRATULATION_DATE_KEY = "congratulation_date"

# Date
DATE_PATTERN = "%Y.%m.%d"
DAYS_OF_UPCOMING_RANGE = 7

# Day Of Week | Holidays
SATURDAY = 6
SUNDAY = 7


# =====================
# Entities module
# =====================
"""
Entities module for the assistant bot.

Defines core classes for contact and birthday management.
"""


class Field:
    """
    Base class for fields in records.

    Stores a value and provides string representations.

    Attributes:
        value (str): The value stored in the field.
    """
    def __init__(self, value):
        """
        Args:
            value (str): The value to store in the field.
        """
        self.value = value

    def __str__(self):
        """str: The string representation of the value."""
        return str(self.value)

    def __repr__(self):
        """str: The string representation for debugging."""
        return self.__str__()


# Name of user.
# Note that name cannot be empty, exception will be raised otherwise.


class Name(Field):
    """
    Name of a user. Name cannot be empty.

    Args:
        value (str): The name string.

    Raises:
        ValueError: If name is empty.
    """
    def __init__(self, value: str):
        if len(value) == 0:
            raise ValueError("Empty name is not supported")
        super().__init__(value)


# Phone of user.
# Note that it's strongly required that phone contains only numbers, and
# exactly 10 numbers. Exception will be thrown if this condition
# is not fulfilled.


class Phone(Field):
    """
    Phone number of a user. Must be exactly 10 digits.

    Args:
        value (str): The phone number string.

    Raises:
        InvalidPhoneNumberFormatError:
        If phone is not 10 digits or contains non-digits.
    """
    def __init__(self, value: str):
        if len(value) != PHONE_LENGTH:
            raise InvalidPhoneNumberFormatError(
                f"Phone length is not correct, \
                it supposed to have {PHONE_LENGTH} symbols"
            )
        if not value.isdigit():
            raise InvalidPhoneNumberFormatError(
                "Phone number is supposed to contain only digits"
            )
        super().__init__(value)

    def __eq__(self, other):
        """Return True if values are equal (for list operations)."""
        return self.value == other.value


class Birthday(Field):
    """
    Birthday of a user. Must be in DD.MM.YYYY format.

    Args:
        value (str): The birthday string in DD.MM.YYYY format.

    Raises:
        InvalidBirthdayFormatError: If format is invalid.
    """
    RAW_DATE_PATTERN = "%d.%m.%Y"

    def __init__(self, value: str):
        try:
            super().__init__(datetime.strptime(
                value, Birthday.RAW_DATE_PATTERN).date())
        except ValueError:
            raise InvalidBirthdayFormatError(
                "Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        """str: The string representation in DD.MM.YYYY format."""
        return date.strftime(self.value, Birthday.RAW_DATE_PATTERN)


# One Record corresponds to single user, contains name and can contain
# some phone numbers and birthday


class Record:
    """
    Represents a single user record, containing name,
    phone numbers, and birthday.

    Attributes:
        name (Name): The user's name.
        phones (list[Phone]): List of phone numbers.
        birthday (Birthday | None): The user's birthday.
    """
    def __init__(self, name):
        """
        Args:
            name (str): The name of the user.
        """
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def __str__(self):
        """str: String representation of the record."""
        return f"Contact name: {self.name.value}, birthday: \
            {self.birthday}, phones: {'; '.join(p.value for p in self.phones)}"

    def __repr__(self):
        """str: String representation for debugging."""
        return self.__str__()

    def add_phone(self, phone: str):
        """
        Add a phone number to the record.

        Args:
            phone (str): Phone number as string.
        """
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str):
        """
        Remove a phone number from the record.

        Args:
            phone (str): Phone number as string.

        Raises:
            ValueError: If phone is not found.
        """
        self.phones.remove(Phone(phone))

    def edit_phone(self, phone: str, new_phone: str):
        """
        Edit an existing phone number.

        Args:
            phone (str): Old phone number.
            new_phone (str): New phone number.

        Raises:
            NoPhoneError: If old phone is not found.
        """
        phone_object = Phone(phone)
        existing_phone_index = self.phones.index(phone_object)
        if existing_phone_index < 0:
            raise NoPhoneError
        self.phones[existing_phone_index] = Phone(new_phone)

    def find_phone(self, phone: str) -> 'Phone | None':
        """
        Find a phone number in the record.

        Args:
            phone (str): Phone number as string.

        Returns:
            Phone: Phone object if found, else None.
        """
        for maybe_phone in self.phones:
            if maybe_phone.value == phone:
                return maybe_phone

    def add_birthday(self, birthday: str):
        """
        Add a birthday to the record.

        Args:
            birthday (str): Birthday as string in DD.MM.YYYY format.
        """
        self.birthday = Birthday(birthday)


# Contains all info about users and their phone numbers.
# Raw user's name is a key for each record


class AddressBook(UserDict):
    """
    Address book containing all user records.

    The raw user's name is the key for each record.
    """
    def add_record(self, record: Record):
        """
        Add a record to the address book.

        Args:
            record (Record): The record to add.
        """
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        """
        Find a record by name.

        Args:
            name (str): Name of the user.

        Returns:
            Record: The found record.

        Raises:
            NoRecordError: If name not found.
        """
        if name not in self.data:
            raise NoRecordError()
        return self.data.get(name)

    def delete(self, name: str):
        """
        Delete a record by name.

        Args:
            name (str): Name of the user.

        Raises:
            NoRecordError: If name not found.
        """
        if name not in self.data:
            raise NoRecordError()
        self.data.pop(name)

    def all_records(self) -> list[Record]:
        """
        Get a list of all records.

        Returns:
            list[Record]: All records in the address book.
        """
        return list(self.data.values())

    def find_phones(self, name: str) -> list['Phone']:
        """
        Find all phones for a given user.

        Args:
            name (str): Name of the user.

        Returns:
            list[Phone]: List of phone objects.
        """
        return self.find(name).phones

    def get_upcoming_birthdays(self) -> list:
        """
        Get a list of users with upcoming birthdays in the next 7 days.

        Returns:
            list[dict]: List of dicts with fields like 'user'
            and 'congratulation_date'.
        """
        current_date = datetime.today().date()
        current_year = current_date.year
        upcoming_birthdays_result = []

        for record in self.all_records():
            birthday = record.birthday
            if birthday is None:
                continue
            birthday_date = birthday.value
            birthday_month = birthday_date.month
            birthday_day = birthday_date.day
            this_year_birthday_date = date(current_year,
                                           birthday_month, birthday_day)
            is_birthday_passed = this_year_birthday_date < current_date
            congrats_date: date
            if is_birthday_passed:
                congrats_date = date(current_year + 1,
                                     birthday_month, birthday_day)
            else:
                congrats_date = this_year_birthday_date
            congrats_day_of_week = congrats_date.isoweekday()
            is_congrats_date_in_weekend = congrats_day_of_week >= SATURDAY
            if is_congrats_date_in_weekend:
                days_factor = 1 if congrats_day_of_week == SUNDAY else 2
                congrats_date = congrats_date + timedelta(days=days_factor)
            if (congrats_date.toordinal() - current_date.toordinal()) \
                    <= DAYS_OF_UPCOMING_RANGE:
                upcoming_birthdays_result.append({
                    USER_KEY: record,
                    CONGRATULATION_DATE_KEY:
                        datetime.strftime(congrats_date, DATE_PATTERN),
                })
        return upcoming_birthdays_result
