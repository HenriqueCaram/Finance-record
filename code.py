import os
import json
import hashlib
from datetime import datetime

BASE_FOLDER = 'data'
os.makedirs(BASE_FOLDER, exist_ok=True)

users = {}

# function to generate hash for password
def hash_gen(password):
    return hashlib.sha256(password.encode()).hexdigest()

# function to save users
def save_users():
    with open('users.json', 'w') as f:
        json.dump(users, f)

# function to load users
def load_users():
    global users
    try:
        with open('users.json', 'r') as f:
            users = json.load(f)
    except FileNotFoundError:
        users = {}

def fix_usernames():
    global users
    if any(user != user.lower() for user in users):
        users = {user.lower(): password for user, password in users.items()}
        save_users()

# function to load savings data for a user
def load_savings(user):
    savings_path = os.path.join(BASE_FOLDER, user, 'savings.json')
    try:
        with open(savings_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {'goal': None, 'total_saved': 0}

# function to save savings data for a user
def save_savings(user, data):
    savings_path = os.path.join(BASE_FOLDER, user, 'savings.json')
    with open(savings_path, 'w') as f:
        json.dump(data, f)

# function to show savings progress
def show_savings(user):
    data = load_savings(user)
    total_saved = data['total_saved']
    goal = data['goal']

    print(f'\nTotal saved so far: R$ {total_saved}')

    if goal is not None:
        remaining = goal - total_saved
        if remaining <= 0:
            print(f'Goal of R$ {goal} reached! Congratulations!')
        else:
            print(f'Budget goal: R$ {goal}')
            print(f'Remaining to reach goal: R$ {remaining}')
    else:
        print('No budget goal set yet.')

# function to enter (login or offer registration)
def enter():
    user = input('\nUser: ').lower()
    password_und = input('Password: ')

    if user in users and users[user] == hash_gen(password_und):
        print('\nLogin successful!')
        user_menu(user)
    else:
        print('User or password incorrect!')
        print('Do you want to register?')
        print('1 - Yes')
        print('2 - No')
        option = input('Choose: ')

        if option == '1':
            register()
        elif option == '2':
            print('Returning to main menu...')

# function to register a new user
def register():
    user = input('\nNew user: ').lower()

    if user in users:
        print('User already exists!')
        return

    print('Password must be at least 8 characters, contain a number and a special character, and have no spaces.')
    password = input('New password: ')
    password_confirmation = input('Confirm password: ')

    if len(password) < 8:
        print('Password must be at least 8 characters long!')
        return

    if ' ' in password:
        print('Password must not contain spaces!')
        return

    if not any(char.isdigit() for char in password):
        print('Password must contain at least one number!')
        return

    if not any(char in '!@#$%^&*()_+-=[]{}|;:,.<>?/' for char in password):
        print('Password must contain at least one special character!')
        return

    if password == user:
        print('Password must not be the same as the username!')
        return

    if password != password_confirmation:
        print('Passwords do not match!')
        return

    print('Passwords match! Registering...')

    users[user] = hash_gen(password)
    save_users()

    users_path = os.path.join(BASE_FOLDER, user)
    os.makedirs(users_path, exist_ok=True)

    print('\nUser successfully registered!')

# function to get expense category from user
def lable():
    print('How do you categorize this expense?')
    print('1 - Fixed')
    print('2 - Variable')
    print('3 - Investment')
    choice = input('Choose: ')
    categories = {'1': 'Fixed', '2': 'Variable', '3': 'Investment'}
    return categories.get(choice, 'Other')

# function to safely get an integer input
def get_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print('Invalid input. Please enter a valid number.')

# helper to collect multiple expenses
def collect_expenses():
    expenses = 0
    expense_details = []

    amount = get_int('Type the expense amount: ')
    category = lable()
    expenses += amount
    expense_details.append((category, amount))

    while True:
        print('Are there any more expenses?')
        print('1 - Yes')
        print('2 - No')
        more = input('Choose: ')
        if more == '1':
            amount = get_int('Type the expense amount: ')
            category = lable()
            expenses += amount
            expense_details.append((category, amount))
        else:
            break

    return expenses, expense_details

# function to ask for budget goal (any value, no warnings)
def ask_budget_goal(user):
    print('\nDo you want to set a budget goal?')
    print('1 - Yes')
    print('2 - No')
    choice = input('Choose: ')

    if choice == '1':
        goal = get_int('Type your budget goal: ')
        savings = load_savings(user)
        savings['goal'] = goal
        save_savings(user, savings)
        print(f'Budget goal set to R$ {goal}.')

# function to register wage and expenses
def registers(user):
    now = datetime.now()

    wage = 0
    expenses = 0
    limiter = None
    expense_details = []

    print('1 - Register wage')
    print('2 - Register expenses')
    print('3 - Register both (expenses must be total amount for the month)')
    option = input('Choose: ')

    if option == '1':
        wage = get_int('Type the wage: ')

        print('Do you want to set a spending limiter?')
        print('1 - Yes')
        print('2 - No')
        limiter_option = input('Choose: ')

        if limiter_option == '1':
            limiter = get_int('Type the limiter amount: ')

            if limiter >= wage * 0.5:
                print('Warning: Your limiter is higher than 50% of your wage!')
                print('Do you want to continue?')
                print('1 - Yes')
                print('2 - No')
                cont = input('Choose: ')
                if cont != '1':
                    print(f'Ok, limiter set to R$ {limiter}.')
                    print('Going back to menu...')
                    return

        print('Do you want to add your expenses now?')
        print('1 - Yes')
        print('2 - No')
        if input('Choose: ') == '1':
            expenses, expense_details = collect_expenses()

    elif option == '2':
        expenses, expense_details = collect_expenses()

    elif option == '3':
        wage = get_int('Type the wage: ')
        expenses = get_int('Type the total expenses for the month: ')

    else:
        print('Invalid option.')
        return

    leftover = wage - expenses

    print(f'\nLeftover after expenses: R$ {leftover}.')

    # ask for budget goal right after expenses
    ask_budget_goal(user)

    # update cumulative savings
    savings = load_savings(user)
    savings['total_saved'] += leftover
    save_savings(user, savings)

    # show savings progress
    show_savings(user)

    # write to register file
    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    with open(file_path, "a") as file:
        file.write('-------------------------------\n')
        file.write(f'{now.strftime("%c")}\n')
        if wage:
            file.write(f'Wage: R$ {wage}\n')
        for category, amount in expense_details:
            file.write(f'Expense ({category}): R$ {amount}\n')
        if expenses:
            file.write(f'Total Expenses: R$ {expenses}\n')
        file.write(f'Leftover: R$ {leftover}\n')
        if limiter is not None:
            file.write(f'Spending Limiter: R$ {limiter}\n')
        if savings['goal'] is not None:
            file.write(f'Budget Goal: R$ {savings["goal"]}\n')
            remaining = savings['goal'] - savings['total_saved']
            file.write(f'Total Saved: R$ {savings["total_saved"]}\n')
            file.write(f'Remaining to Goal: R$ {max(remaining, 0)}\n')
        file.write('-------------------------------\n')

    print(f"\nRegistered for {user} successfully!")

# function to delete a line from the register
def delete_register(user):
    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    if not os.path.exists(file_path):
        print('No registers found.')
        return

    show_registers(user)
    num = get_int('Which line number do you want to delete? ')

    with open(file_path, "r") as file:
        lines = file.readlines()

    if 1 <= num <= len(lines):
        del lines[num - 1]
        with open(file_path, "w") as file:
            file.writelines(lines)
        print(f"Line {num} deleted successfully!")
    else:
        print("Invalid number!")

# function to edit a line in the register
def edit_register(user):
    file_path = os.path.join(BASE_FOLDER, user, "register.txt")

    if not os.path.exists(file_path):
        print('No registers found.')
        return

    show_registers(user)
    num = get_int('Which line number do you want to edit? ')

    with open(file_path, "r") as file:
        lines = file.readlines()

    if 1 <= num <= len(lines):
        new_content = input("Enter the new content: ")
        lines[num - 1] = new_content + "\n"
        with open(file_path, "w") as file:
            file.writelines(lines)
        print(f"Line {num} edited successfully!")
    else:
        print("Invalid number!")

# function to show all registers
def show_registers(user):
    user_path = os.path.join(BASE_FOLDER, user, 'register.txt')

    if os.path.exists(user_path):
        with open(user_path, 'r') as file:
            content = file.read()
            print('Here are your registers:\n')
            for index, line in enumerate(content.splitlines()):
                print(f'{index + 1} - {line}')
    else:
        print('No registers found...')

# user menu after login
def user_menu(user):
    while True:
        print(f'\n¨¨ USER MENU ({user}) ¨¨')
        print('-----------------------------')
        print('1 - Register wage and expenses')
        print('2 - Show register')
        print('3 - Delete register')
        print('4 - Edit register')
        print('5 - Show savings progress')
        print('6 - Logout')

        user_option = input('\nChoose: ')

        if user_option == '1':
            registers(user)
        elif user_option == '2':
            show_registers(user)
        elif user_option == '3':
            delete_register(user)
        elif user_option == '4':
            edit_register(user)
        elif user_option == '5':
            show_savings(user)
        elif user_option == '6':
            print('\nLogging out...')
            break
        else:
            print('Invalid option.')

load_users()
fix_usernames()

# main menu
while True:
    print('\n¨¨ FINANCE RECORD ¨¨')
    print('---------------------------')
    print('1 - Enter')
    print('2 - Exit')

    option = input('\nChoose an option: ')

    if option == '1':
        enter()
    elif option == '2':
        exit('\nThank you for using our program!')
    else:
        print('Invalid option!')