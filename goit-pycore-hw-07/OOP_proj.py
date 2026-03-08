from collections import UserDict
from datetime import datetime, timedelta


# ===== Базовий клас =====
class Field:
    def __init__(self, value):
        self.value = value


# ===== Ім'я контакту =====
class Name(Field):
    pass


# ===== Телефон =====
class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone must contain 10 digits")
        super().__init__(value)


# ===== День народження =====
class Birthday(Field):
    def __init__(self, value):
        try:
            date = datetime.strptime(value, "%d.%m.%Y")
            super().__init__(date)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


# ===== Контакт =====
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    # додати телефон
    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    # змінити телефон
    def edit_phone(self, old_phone, new_phone):
        for p in self.phones:
            if p.value == old_phone:
                self.phones.remove(p)
                self.phones.append(Phone(new_phone))
                return
        raise ValueError("Phone not found")

    # знайти телефон
    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    # додати день народження
    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    # показати день народження
    def show_birthday(self):
        if self.birthday:
            return self.birthday.value.strftime("%d.%m.%Y")
        return "Birthday not set"


# ===== Адресна книга =====
class AddressBook(UserDict):

    # додати контакт
    def add_record(self, record):
        self.data[record.name.value] = record

    # знайти контакт
    def find(self, name):
        return self.data.get(name)

    # всі контакти
    def all(self):
        return self.data.values()

    # дні народження на наступний тиждень
    def get_upcoming_birthdays(self):

        today = datetime.today().date()
        upcoming = []

        for record in self.data.values():

            if not record.birthday:
                continue

            birthday = record.birthday.value.date()
            birthday_this_year = birthday.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            delta_days = (birthday_this_year - today).days

            if delta_days <= 7:

                congratulation_date = birthday_this_year

                # якщо вихідний → переносимо на понеділок
                if congratulation_date.weekday() >= 5:
                    congratulation_date += timedelta(days=(7 - congratulation_date.weekday()))

                upcoming.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                })

        return upcoming


# ===== Декоратор обробки помилок =====
def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except KeyError:
            return "Contact not found"
        except IndexError:
            return "Not enough arguments"
    return wrapper


# ===== Команди бота =====
@input_error
def add_contact(args, book):
    name, phone, *_ = args

    record = book.find(name)

    message = "Contact updated."

    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."

    if phone:
        record.add_phone(phone)

    return message


@input_error
def change_contact(args, book):
    name, old_phone, new_phone = args

    record = book.find(name)

    if record is None:
        raise ValueError("Contact not found")

    record.edit_phone(old_phone, new_phone)

    return "Phone updated."


@input_error
def show_phone(args, book):
    name = args[0]

    record = book.find(name)

    if record:
        phones = "; ".join(p.value for p in record.phones)
        return phones

    raise ValueError("Contact not found")


@input_error
def add_birthday(args, book):
    name, birthday = args

    record = book.find(name)

    if record is None:
        raise ValueError("Contact not found")

    record.add_birthday(birthday)

    return "Birthday added."


@input_error
def show_birthday(args, book):
    name = args[0]

    record = book.find(name)

    if record is None:
        raise ValueError("Contact not found")

    return record.show_birthday()


@input_error
def birthdays(args, book):

    upcoming = book.get_upcoming_birthdays()

    if not upcoming:
        return "No birthdays next week."

    result = []

    for item in upcoming:
        result.append(f"{item['name']} - {item['congratulation_date']}")

    return "\n".join(result)


# ===== Парсинг команди =====
def parse_input(user_input):
    parts = user_input.split()
    command = parts[0].lower()
    args = parts[1:]
    return command, args


# ===== Головна функція =====
def main():

    book = AddressBook()

    print("Welcome to the assistant bot!")

    while True:

        user_input = input("Enter a command: ")

        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":

            for record in book.all():
                phones = "; ".join(p.value for p in record.phones)
                print(f"{record.name.value}: {phones}")

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command")


if __name__ == "__main__":
    main()