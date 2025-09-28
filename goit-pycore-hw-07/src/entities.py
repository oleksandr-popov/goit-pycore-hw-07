from collections import UserDict
from datetime import datetime, date, timedelta
from exceptions import (
    NoRecordError,
    InvalidPhoneNumberFormatError,
    InvalidBirthdayFormatError,
    NoPhoneError,
)

PHONE_LENGTH = 10
USER_KEY = "user"
BIRTHDAY_KEY = "birthday"
CONGRATULATION_DATE_KEY = "congratulation_date"
DATE_PATTERN = "%Y.%m.%d"
DAYS_OF_UPCOMING_RANGE = 7
ISO_SATURDAY = 6
ISO_SUNDAY = 7


# Base class for fields in Records.
# Implements holding of some data as string,
# and rendering of this data via __str__ method.


class Field:
    """
    Base class for fields in Records.
    Holds data as a string and renders it via __str__.
    """

    def __init__(self, value):
        """
        Initialize a Field with a value.
        Args:
            value: The value to store in the field.
        """
        self.value = value

    def __str__(self):
        """Return the string representation of the value."""
        return str(self.value)

    def __repr__(self):
        """Return the string representation for debugging."""
        return self.__str__()


# Name of user.
# Note that name cannot be empty, exception will be raised otherwise.


class Name(Field):
    """
    Name of user. Name cannot be empty.
    Raises:
        ValueError: If name is empty.
    """

    def __init__(self, value: str):
        """
        Initialize a Name field.
        Args:
            value: The name string.
        Raises:
            ValueError: If name is empty.
        """
        if len(value) == 0:
            raise ValueError("Empty name is not supported")
        super().__init__(value)


# Phone of user.
# Note that it's strongly required that phone contains only numbers, and
# exactly 10 numbers. Exception will be thrown if this condition
# is not fulfilled.


class Phone(Field):
    """
    Phone of user. Must be exactly 10 digits.
    Raises:
        InvalidPhoneNumberFormatError: If phone is not 10 digits or
        contains non-digits.
    """

    def __init__(self, value: str):
        """
        Initialize a Phone field.
        Args:
            value: The phone number string.
        Raises:
            InvalidPhoneNumberFormatError: If phone is not 10 digits or
            contains non-digits.
        """
        if len(value) != PHONE_LENGTH:
            raise InvalidPhoneNumberFormatError(
                f"Phone length is not correct, it supposed to have \
                    {PHONE_LENGTH} symbols"
            )
        if not value.isdigit():
            raise InvalidPhoneNumberFormatError(
                "Phone number is supposed to contain only digits"
            )
        super().__init__(value)

    def __eq__(self, other):
        """Equality based on value for list operations."""
        return self.value == other.value


class Birthday(Field):
    """
    Birthday of user. Must be in DD.MM.YYYY format.
    Raises:
        InvalidBirthdayFormatError: If format is invalid.
    """

    RAW_DATE_PATTERN = "%d.%m.%Y"

    def __init__(self, value: str):
        """
        Initialize a Birthday field.
        Args:
            value: The birthday string in DD.MM.YYYY format.
        Raises:
            InvalidBirthdayFormatError: If format is invalid.
        """
        try:
            super().__init__(datetime.strptime(
                value, Birthday.RAW_DATE_PATTERN).date())
        except ValueError:
            raise InvalidBirthdayFormatError(
                "Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        """Return the string representation in DD.MM.YYYY format."""
        return date.strftime(self.value, Birthday.RAW_DATE_PATTERN)


# One Record corresponds to single user, contains name and can contain
# some phone numbers and birthday


class Record:
    """
    One Record corresponds to a single user, contains name,
    phone numbers, and birthday.
    """

    def __init__(self, name):
        """
        Initialize a Record with a name.
        Args:
            name: The name of the user.
        """
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def __str__(self):
        """Return a string representation of the record."""
        return f"Contact name: {self.name.value}, birthday: {self.birthday}, \
            phones: {'; '.join(p.value for p in self.phones)}"

    def __repr__(self):
        """Return a string representation for debugging."""
        return self.__str__()

    def add_phone(self, phone: str):
        """
        Add a phone number to the record.
        Args:
            phone: Phone number as string.
        """
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str):
        """
        Remove a phone number from the record.
        Args:
            phone: Phone number as string.
        Raises:
            ValueError: If phone is not found.
        """
        self.phones.remove(Phone(phone))

    def edit_phone(self, phone: str, new_phone: str):
        """
        Edit an existing phone number.
        Args:
            phone: Old phone number.
            new_phone: New phone number.
        Raises:
            NoPhoneError: If old phone is not found.
        """
        phone_object = Phone(phone)
        existing_phone_index = self.phones.index(phone_object)
        if existing_phone_index < 0:
            raise NoPhoneError
        self.phones[existing_phone_index] = Phone(new_phone)

    def find_phone(self, phone: str) -> Phone:
        """
        Find a phone number in the record.
        Args:
            phone: Phone number as string.
        Returns:
            Phone object if found, else None.
        """
        for maybe_phone in self.phones:
            if maybe_phone.value == phone:
                return maybe_phone

    def add_birthday(self, birthday: str):
        """
        Add a birthday to the record.
        Args:
            birthday: Birthday as string in DD.MM.YYYY format.
        """
        self.birthday = Birthday(birthday)


# Contains all info about users and their phone numbers.
# Raw user's name is a key for each record


class AddressBook(UserDict):
    """
    Contains all info about users and their phone numbers.
    Raw user's name is a key for each record.
    """

    def add_record(self, record: Record):
        """
        Add a record to the address book.
        Args:
            record: Record object.
        """
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        """
        Find a record by name.
        Args:
            name: Name of the user.
        Returns:
            Record object.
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
            name: Name of the user.
        Raises:
            NoRecordError: If name not found.
        """
        if name not in self.data:
            raise NoRecordError()
        self.data.pop(name)

    def all_records(self) -> list[Record]:
        """Return a list of all records."""
        return list(self.data.values())

    def find_phones(self, name: str) -> list[Record]:
        """
        Find all phones for a given user.
        Args:
            name: Name of the user.
        Returns:
            List of Phone objects.
        """
        return self.find(name).phones

    def get_upcoming_birthdays(self) -> list:
        """
        Returns list of user's records with upcoming birthdays in the
        next 7 days.
        Returns:
            List of dicts with fields like 'user' and 'congratulation_date'.
        """
        current_date = datetime.today().date()
        current_year = current_date.year
        upcoming_birthdays_result = []

        # iterate throudg users to find out who has upcoming birthday
        for record in self.all_records():

            # parse user's birthdate
            birthday = record.birthday
            if birthday is None:
                # seems it's a user with no birthday added
                continue

            birthday_date = birthday.value

            # figure out date of celebration this year
            birthday_month = birthday_date.month
            birthday_day = birthday_date.day
            this_year_birthday_date = date(current_year,
                                           birthday_month, birthday_day)

            is_birthday_passed = this_year_birthday_date < current_date

            congrats_date: date
            if is_birthday_passed:
                # we will check for date in next year
                congrats_date = date(current_year + 1,
                                     birthday_month, birthday_day)
            else:
                congrats_date = this_year_birthday_date

            # we have to move congrats date if it's on weekend
            congrats_day_of_week = congrats_date.isoweekday()
            is_congrats_date_in_weekend = congrats_day_of_week >= ISO_SATURDAY
            if is_congrats_date_in_weekend:
                # we will add one day is this is Sunday,
                # and two if this is Saturday
                days_factor = 1 if congrats_day_of_week == ISO_SUNDAY else 2
                congrats_date = congrats_date + timedelta(days=days_factor)

            # we now have final congrats date, now let's figure out should we
            # include it in upcoming list

            if (
                congrats_date.toordinal() - current_date.toordinal()
            ) <= DAYS_OF_UPCOMING_RANGE:
                upcoming_birthdays_result.append(
                    {
                        USER_KEY: record,
                        CONGRATULATION_DATE_KEY: datetime.strftime(
                            congrats_date, DATE_PATTERN
                        ),
                    }
                )
            # otherwise congrats date is not soon enough, so we do not consider
            # it's as upcoming for now

        return upcoming_birthdays_result
